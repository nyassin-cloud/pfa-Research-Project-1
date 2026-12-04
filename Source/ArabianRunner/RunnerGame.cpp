#include "RunnerGame.h"
#include "Camera/CameraComponent.h"
#include "Components/SceneComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/AudioComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Engine/PostProcessVolume.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Components/InputComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "InputCoreTypes.h"
#include "CollisionQueryParams.h"
#include "CollisionShape.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Sound/SoundBase.h"
#include "Sound/AmbientSound.h"
#if WITH_EDITOR
#include "HAL/IConsoleManager.h"
#endif

namespace Runner
{
    constexpr int32 WinCoins = 200;
    constexpr float LaneWidth = 260.f;
    constexpr float StartSpeed = 3200.f;
    constexpr float MaxSpeed = 5600.f;
    constexpr float Gravity = 4200.f;
    constexpr float JumpImpulse = 1580.f;
    constexpr float WarningLead = 3.2f;
    const FString SaveSlot = TEXT("ArabianRunner_Best");
    constexpr float SceneLoopLength = 48000.f;
    TWeakObjectPtr<ARunnerPawn> SceneryOwner;
    TArray<TWeakObjectPtr<AActor>> LoopActors;
    TArray<TWeakObjectPtr<AActor>> LoopTerrain;
    struct FWildlifeMotion
    {
        TWeakObjectPtr<AActor> Actor;
        FVector Origin;
        float Phase = 0;
        float WalkTime = 0;
        bool Flying = false;
        bool WasWalking = false;
    };
    TArray<FWildlifeMotion> Wildlife;
    int32 LastFootstepIndex = -1;
    int32 IntroTrapIndex = 0;
    int32 TrapRowIndex = 0;
    TWeakObjectPtr<AActor> Creature;
    float CreatureBaseZ = 0;
    FRotator CreatureFacing;
    TWeakObjectPtr<USpotLightComponent> Lantern;
    TWeakObjectPtr<UAudioComponent> Breathing;
    TWeakObjectPtr<UAudioComponent> Heartbeat;
    TWeakObjectPtr<UDirectionalLightComponent> Sun;
    TWeakObjectPtr<USkyLightComponent> Sky;
    TWeakObjectPtr<USkyAtmosphereComponent> Atmosphere;
    TWeakObjectPtr<UExponentialHeightFogComponent> Fog;
    TWeakObjectPtr<APostProcessVolume> Grade;
    TArray<TWeakObjectPtr<UPointLightComponent>> StreetLights;
    TArray<TWeakObjectPtr<UMaterialInstanceDynamic>> LampFlames;
    TWeakObjectPtr<UAudioComponent> Music;
    float MenuTime=0;
    float Dusk=0, MoodClock=0;
    void UpdateMood(float Dt,int32 Coins,bool Force=false)
    {
        const float T=FMath::Clamp((Coins-30.f)/150.f,0.f,1.f);
        const float Target=T*T*(3-2*T);
        Dusk=Force ? Target : FMath::FInterpTo(Dusk,Target,Dt,1.5f);
        MoodClock+=Dt; if (!Force && MoodClock<.1f) return; MoodClock=0;
        const float Lamps=FMath::Clamp((Dusk-.15f)/.6f,0.f,1.f);
        if (Sun.IsValid()) { Sun->SetIntensity(FMath::Lerp(7.f,5.f,Dusk)); Sun->SetLightColor(FMath::Lerp(FLinearColor(1,.78f,.52f),FLinearColor(.76f,.84f,1),Dusk)); }
        if (Sky.IsValid()) { Sky->SetIntensity(FMath::Lerp(1.3f,1.1f,Dusk)); Sky->SetLightColor(FMath::Lerp(FLinearColor(1,1,1),FLinearColor(.8f,.87f,1),Dusk)); }
        if (Atmosphere.IsValid()) Atmosphere->SetSkyLuminanceFactor(FMath::Lerp(FLinearColor(.95f,.78f,.58f),FLinearColor(.38f,.45f,.6f),Dusk));
        if (Fog.IsValid()) { Fog->SetFogDensity(FMath::Lerp(.0045f,.006f,Dusk)); Fog->SetFogInscatteringColor(FMath::Lerp(FLinearColor(.65f,.43f,.23f),FLinearColor(.25f,.31f,.4f),Dusk)); }
        if (Grade.IsValid())
        {
            auto& P=Grade->Settings;
            P.bOverride_AutoExposureBias=true; P.AutoExposureBias=FMath::Lerp(.25f,.4f,Dusk);
            P.bOverride_AmbientCubemapIntensity=true; P.AmbientCubemapIntensity=FMath::Lerp(.42f,.38f,Dusk);
            P.bOverride_AmbientCubemapTint=true; P.AmbientCubemapTint=FMath::Lerp(FLinearColor(1,.98f,.92f),FLinearColor(.95f,.78f,.58f),Dusk);
            P.bOverride_VignetteIntensity=true; P.VignetteIntensity=FMath::Lerp(.15f,.25f,Dusk);
        }
        if (Lantern.IsValid()) Lantern->SetIntensity(Lamps*23000.f);
        for (auto& L : StreetLights) if (L.IsValid()) L->SetIntensity(Lamps*5500.f);
        for (auto& M : LampFlames) if (M.IsValid()) M->SetScalarParameterValue(TEXT("LampPower"),Lamps*3.f);
    }
    struct FEscapeMovedInstance { TWeakObjectPtr<UInstancedStaticMeshComponent> Component; int32 Index; FTransform Local; };
    TArray<FEscapeMovedInstance> EscapeMovedInstances;
    void PlayCue(UWorld* World, const TCHAR* Name, const FVector& Position, float Volume, float Pitch = 1.f)
    {
        if (Volume <= .01f) return;
        if (auto* Sound = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/ArabianRunner/Audio/%s.%s"), Name, Name)))
            UGameplayStatics::PlaySoundAtLocation(World, Sound, Position, Volume, Pitch);
    }
    float GroundHeight(float X, float Y)
    {
        X = FMath::Fmod(X + 3000.f, SceneLoopLength) - 3000.f;
        auto Sample = [Y](float P)
        {
            const float W = 1.f - FMath::Exp(-FMath::Square(FMath::Max(0.f, FMath::Abs(Y) - 550.f)) / 6500000.f);
            return W * (310.f + 180.f * FMath::Sin(P/4100.f + Y/3200.f) + 150.f * FMath::Sin(Y/2000.f - P/6300.f) + 90.f * FMath::Cos(P/1800.f + Y/2600.f)) + 3.f * FMath::Sin(P/250.f) * FMath::Exp(-FMath::Abs(Y)/700.f);
        };
        const float Edge = FMath::Min(X + 3000.f, 45000.f - X);
        if (Edge >= 2000.f) return Sample(X);
        float T = FMath::Clamp(Edge / 2000.f, 0.f, 1.f); T = T*T*(3.f-2.f*T);
        return FMath::Lerp((Sample(-3000.f)+Sample(45000.f))*.5f, Sample(X), T);
    }

    void EnableSolid(UStaticMeshComponent* Component)
    {
        if (!Component) return;
        Component->SetCollisionObjectType(ECC_WorldStatic);
        Component->SetCollisionResponseToAllChannels(ECR_Ignore);
        Component->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
        Component->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    }
}

ARunnerGameMode::ARunnerGameMode()
{
    DefaultPawnClass = ARunnerPawn::StaticClass();
    HUDClass = ARunnerHUD::StaticClass();
}

ARunnerPawn::ARunnerPawn()
{
    PrimaryActorTick.bCanEverTick = true;
    RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
    Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("ChaseCamera"));
    Camera->SetupAttachment(RootComponent);
    Camera->SetRelativeLocation(FVector(-720, 125, 145));
    Camera->SetRelativeRotation(FRotator(-4.5f, -9, 0));
    Camera->FieldOfView = 78;
    Explorer = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("Explorer"));
    Explorer->SetupAttachment(RootComponent);
    Explorer->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Explorer->SetRelativeRotation(FRotator(0, -90, 0));
    auto* RouteLight=CreateDefaultSubobject<USpotLightComponent>(TEXT("RunnerLantern"));
    RouteLight->SetupAttachment(RootComponent); RouteLight->SetRelativeLocation(FVector(90,0,160));
    RouteLight->SetRelativeRotation(FRotator(-8,0,0)); RouteLight->SetIntensity(18000.f);
    RouteLight->SetAttenuationRadius(12000.f); RouteLight->SetOuterConeAngle(48.f);
    RouteLight->SetInnerConeAngle(30.f); RouteLight->SetLightColor(FLinearColor(1.f,.7f,.38f)); RouteLight->SetCastShadows(false);
    auto* Breath=CreateDefaultSubobject<UAudioComponent>(TEXT("JinnBreath")); Breath->SetupAttachment(RootComponent); Breath->bAutoActivate=false;
    auto* Pulse=CreateDefaultSubobject<UAudioComponent>(TEXT("FearPulse")); Pulse->SetupAttachment(RootComponent); Pulse->bAutoActivate=false;
    AutoPossessPlayer = EAutoReceiveInput::Player0;
}

UStaticMeshComponent* ARunnerPawn::AddMesh(UStaticMesh* Mesh, const FVector& Position, const FVector& Scale, UMaterialInterface* Material)
{
    UStaticMeshComponent* Component = NewObject<UStaticMeshComponent>(this);
    AddInstanceComponent(Component);
    Component->SetupAttachment(RootComponent);
    Component->SetStaticMesh(Mesh);
    Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Component->SetRelativeLocation(Position);
    Component->SetRelativeScale3D(Scale);
    Component->SetMobility(EComponentMobility::Movable);
    if (Material) Component->SetMaterial(0, Material);
    Component->RegisterComponent();
    return Component;
}

void ARunnerPawn::BeginPlay()
{
    Super::BeginPlay();
    Runner::Lantern=FindComponentByClass<USpotLightComponent>();
    Runner::Breathing.Reset(); Runner::Heartbeat.Reset();
    TArray<UAudioComponent*> Audio; GetComponents<UAudioComponent>(Audio);
    for (auto* C : Audio)
    {
        if (C->GetFName()==TEXT("JinnBreath")) { Runner::Breathing=C; C->SetSound(LoadObject<USoundBase>(nullptr,TEXT("/Game/ArabianRunner/Audio/JinnBreath.JinnBreath"))); }
        if (C->GetFName()==TEXT("FearPulse")) { Runner::Heartbeat=C; C->SetSound(LoadObject<USoundBase>(nullptr,TEXT("/Game/ArabianRunner/Audio/FearPulse.FearPulse"))); }
    }
    Runner::Music.Reset();
    Runner::Sun.Reset(); Runner::Sky.Reset(); Runner::Atmosphere.Reset(); Runner::Fog.Reset(); Runner::Grade.Reset(); Runner::StreetLights.Empty(); Runner::LampFlames.Empty();
    // The route streams around the origin, avoiding large-world precision drift.
    SetActorLocation(FVector::ZeroVector);
    TArray<AActor*> PreviewActors;
    for (const FName Tag : {FName(TEXT("AR_VolumeJinn")), FName(TEXT("AR_PlayerPreview")), FName(TEXT("AR_TrapPreview"))})
    {
        PreviewActors.Reset();
        UGameplayStatics::GetAllActorsWithTag(GetWorld(), Tag, PreviewActors);
        for (auto* Preview : PreviewActors) { Preview->SetActorHiddenInGame(true); Preview->SetActorEnableCollision(false); }
    }
    TArray<AActor*> LevelActors;
    UGameplayStatics::GetAllActorsOfClass(GetWorld(), AActor::StaticClass(), LevelActors);
    for (AActor* A : LevelActors)
    {
        if (auto* C=A->FindComponentByClass<UDirectionalLightComponent>()) Runner::Sun=C;
        if (auto* C=A->FindComponentByClass<USkyLightComponent>()) Runner::Sky=C;
        if (auto* C=A->FindComponentByClass<USkyAtmosphereComponent>()) Runner::Atmosphere=C;
        if (auto* C=A->FindComponentByClass<UExponentialHeightFogComponent>()) Runner::Fog=C;
        if (auto* C=Cast<APostProcessVolume>(A)) Runner::Grade=C;
        if (A->ActorHasTag(TEXT("AR_EerieScore"))) Runner::Music=A->FindComponentByClass<UAudioComponent>();
        if (A->ActorHasTag(TEXT("AR_DuskLantern"))) if (auto* C=A->FindComponentByClass<UPointLightComponent>()) Runner::StreetLights.Add(C);
        if (A->ActorHasTag(TEXT("AR_DuskBulb"))) if (auto* C=A->FindComponentByClass<UStaticMeshComponent>()) Runner::LampFlames.Add(C->CreateAndSetMaterialInstanceDynamic(0));
    }
    Runner::UpdateMood(0,0,true);
    if (Runner::Music.IsValid()) { Runner::Music->SetSound(LoadObject<USoundBase>(nullptr,TEXT("/Game/ArabianRunner/Audio/EerieDesertScore.EerieDesertScore"))); Runner::Music->SetVolumeMultiplier(.16f); Runner::Music->Play(); }
    for (AActor* Actor : LevelActors)
    {
        if (Actor->ActorHasTag(TEXT("AR_AtmosphericDust")) || Actor->ActorHasTag(TEXT("AR_LoopTerrain"))) { Actor->SetActorEnableCollision(false); continue; }
        if (Actor == this || Actor->ActorHasTag(TEXT("AR_TrapPreview")) || Actor->ActorHasTag(TEXT("AR_PlayerPreview")) || Actor->ActorHasTag(TEXT("AR_VolumeJinn")) || Actor->ActorHasTag(TEXT("AR_AtmosphericDust"))) continue;
        TArray<UStaticMeshComponent*> Components;
        Actor->GetComponents<UStaticMeshComponent>(Components);
        for (auto* Component : Components)
        {
            UStaticMesh* Mesh = Component->GetStaticMesh();
            if (!Mesh) continue;
            const FString Path = Mesh->GetPathName();
            // Soft foliage remains permeable; architecture, furniture, rocks and
            // the solid trunks/giant fungi use their actual triangle geometry.
            if (Path.Contains(TEXT("/Foliage/")) || Actor->GetName().StartsWith(TEXT("Jinn"))) { Component->SetCollisionEnabled(ECollisionEnabled::NoCollision); continue; }
            Runner::EnableSolid(Component);
        }
    }
    if (!Art) Art = LoadObject<URunnerArt>(nullptr, TEXT("/Game/ArabianRunner/Data/DA_RunnerArt.DA_RunnerArt"));
    Plane = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));
    Sphere = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"));
    ReadBest();
    Runner::SceneryOwner = this;
    Runner::Creature.Reset();
    for (AActor* Actor : LevelActors)
        if (Actor->ActorHasTag(TEXT("AR_JinnCreature")))
        {
            Runner::Creature = Actor;
            Runner::CreatureBaseZ = Actor->GetActorLocation().Z;
            Runner::CreatureFacing = Actor->GetActorRotation();
            Actor->SetActorEnableCollision(false);
            if (auto* Root = Actor->GetRootComponent()) Root->SetMobility(EComponentMobility::Movable);
            Actor->AttachToComponent(RootComponent, FAttachmentTransformRules::KeepWorldTransform);
            break;
        }
    Runner::LoopActors.Empty();
    TArray<AActor*> LoopWorld;
    UGameplayStatics::GetAllActorsWithTag(GetWorld(), TEXT("AR_LoopScenery"), LoopWorld);
    for (AActor* Actor : LoopWorld)
    {
        TArray<USceneComponent*> Components;
        Actor->GetComponents<USceneComponent>(Components);
        for (auto* Component : Components) Component->SetMobility(EComponentMobility::Movable);
        Runner::LoopActors.Add(Actor);
    }
    Runner::LoopTerrain.Empty();
    TArray<AActor*> TerrainActors;
    UGameplayStatics::GetAllActorsWithTag(GetWorld(), TEXT("AR_LoopTerrain"), TerrainActors);
    for (AActor* Terrain : TerrainActors)
    {
        if (auto* Root = Terrain->GetRootComponent()) Root->SetMobility(EComponentMobility::Movable);
        Runner::LoopTerrain.Add(Terrain);
    }
    Runner::Wildlife.Empty();
    int32 WildlifeIndex = 0;
    for (AActor* Actor : LevelActors)
    {
        if (!Actor->ActorHasTag(TEXT("AR_RoamingDeer")) && !Actor->ActorHasTag(TEXT("AR_FlyingBird"))) continue;
        Runner::FWildlifeMotion Motion;
        Motion.Actor = Actor;
        Motion.Origin = Actor->GetActorLocation();
        Motion.Phase = WildlifeIndex++ * 1.731f;
        Motion.Flying = Actor->ActorHasTag(TEXT("AR_FlyingBird"));
        Runner::Wildlife.Add(Motion);
    }
    Random.Initialize(5232);
    if (Art)
    {
        USkeletalMesh* Mesh = Art->Explorer.LoadSynchronous();
        if (Mesh) Explorer->SetSkeletalMeshAsset(Mesh);
        AnimationMesh = Explorer;
        if (UClass* MetaHumanClass = Art->MetaHuman.LoadSynchronous())
        {
            ExplorerActor = GetWorld()->SpawnActor<AActor>(MetaHumanClass, FTransform::Identity);
            if (ExplorerActor)
            {
                Explorer->SetRelativeRotation(FRotator::ZeroRotator);
                ExplorerActor->AttachToComponent(Explorer, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
                ExplorerActor->SetActorRelativeRotation(FRotator(0, -90, 0));
                TArray<USkeletalMeshComponent*> Parts;
                ExplorerActor->GetComponents<USkeletalMeshComponent>(Parts);
                for (auto* Part : Parts)
                {
                    Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
                    if (Part->GetName().Equals(TEXT("Body"), ESearchCase::IgnoreCase)) AnimationMesh = Part;
                }
            }
        }
        ArtReady = (Mesh || ExplorerActor) && Art->Run.LoadSynchronous() && Art->Jump.LoadSynchronous() && Art->Slide.LoadSynchronous();
        for (int32 I = 0; I < 4; ++I)
        {
            UMaterialInterface* GroundMaterial = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/ArabianRunner/Materials/M_InfiniteSand.M_InfiniteSand"));
            auto* Floor = AddMesh(Plane, FVector(I * 12000 - 6000, 0, -5), FVector(120,120,1), GroundMaterial);
            Floor->SetCastShadow(false);
            Floors.Add(Floor);
        }
        for (UStaticMesh* MeshAsset : {Art->Rock.LoadSynchronous(), Art->Ledge.LoadSynchronous()})
        {
            if (!MeshAsset) continue;
            auto* Instances = NewObject<UInstancedStaticMeshComponent>(this);
            AddInstanceComponent(Instances);
            Instances->SetupAttachment(RootComponent);
            Instances->SetStaticMesh(MeshAsset);
            Instances->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Instances->SetMobility(EComponentMobility::Movable);
            Instances->RegisterComponent();
            Scenery.Add(Instances);
        }
        // Animated textured smoke cards form a continuous humanoid silhouette.
        // There is no opaque demon mesh underneath.
        UMaterialInterface* Smoke = Art->Smoke.LoadSynchronous();
        if (UMaterialInterface* Volume = Art->SmokeVolume.LoadSynchronous())
        {
            UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
            JinnVolume = AddMesh(Cube, FVector(-430, 0, 350), FVector(2.16f, 2.88f, 4.f), Volume);
            JinnVolume->SetCastShadow(false);
        }
        if (Smoke && !JinnVolume)
        {
            for (int32 I = 0; I < 96; ++I)
            {
                auto* Card = AddMesh(Plane, FVector::ZeroVector, FVector(1), Smoke);
                Card->SetCastShadow(false);
                SmokeCards.Add(Card);
            }
        }
        // The pursuer uses its own model; no floating oval eye meshes.
    }
    Prompt = ArtReady ? TEXT("Press ENTER to enter the dunes") : TEXT("Character assembly pending - ENTER previews gameplay");
    if (AnimationMesh && Height <= 0 && SlideTime <= 0) AnimationMesh->bPauseAnims = !RunHeld || Dead;
    UpdateScenery();
    UpdateDemon(0);
}

void ARunnerPawn::SetupPlayerInputComponent(UInputComponent* Input)
{
    Super::SetupPlayerInputComponent(Input);
    Input->BindKey(EKeys::A, IE_Pressed, this, &ARunnerPawn::Left);
    Input->BindKey(EKeys::Left, IE_Pressed, this, &ARunnerPawn::Left);
    Input->BindKey(EKeys::D, IE_Pressed, this, &ARunnerPawn::Right);
    Input->BindKey(EKeys::Right, IE_Pressed, this, &ARunnerPawn::Right);
    Input->BindKey(EKeys::SpaceBar, IE_Pressed, this, &ARunnerPawn::JumpAction);
    Input->BindKey(EKeys::Up, IE_Pressed, this, &ARunnerPawn::JumpAction);
    Input->BindKey(EKeys::S, IE_Pressed, this, &ARunnerPawn::SlideAction);
    Input->BindKey(EKeys::Down, IE_Pressed, this, &ARunnerPawn::SlideAction);
    Input->BindKey(EKeys::LeftControl, IE_Pressed, this, &ARunnerPawn::SlideAction);
    Input->BindKey(EKeys::Enter, IE_Pressed, this, &ARunnerPawn::StartOrRestart);
    Input->BindKey(EKeys::R, IE_Pressed, this, &ARunnerPawn::StartOrRestart);
    Input->BindKey(EKeys::Escape, IE_Pressed, this, &ARunnerPawn::TogglePause);
    Input->BindKey(EKeys::P, IE_Pressed, this, &ARunnerPawn::TogglePause);
    Input->BindKey(EKeys::H, IE_Pressed, this, &ARunnerPawn::GoHome);
}

void ARunnerPawn::RunPressed()
{
    if (!Running || Dead) StartOrRestart();
    RunHeld = true;
}
void ARunnerPawn::RunReleased() { RunHeld = false; }

void ARunnerPawn::GoHome()
{
    Running=false; Paused=false;
    StartOrRestart();
    Running=false; Dead=false; Won=false; Paused=false; RunHeld=false;
    for (auto& H : Hazards) { if (H.Visual.IsValid()) H.Visual->SetVisibility(false); for (auto& S : H.Supports) if (S.IsValid()) S->SetVisibility(false); }
    if (AnimationMesh) AnimationMesh->bPauseAnims=true;
    if (Runner::Music.IsValid()) { Runner::Music->SetSound(LoadObject<USoundBase>(nullptr,TEXT("/Game/ArabianRunner/Audio/EerieDesertScore.EerieDesertScore"))); Runner::Music->SetVolumeMultiplier(.16f); Runner::Music->Play(); }
}

void ARunnerPawn::ReadBest()
{
    if (auto* Saved = Cast<URunnerSave>(UGameplayStatics::LoadGameFromSlot(Runner::SaveSlot, 0))) Best = Saved->BestScore;
}

void ARunnerPawn::StartOrRestart()
{
    if (Running && !Dead) { if (Paused) TogglePause(); return; }
    for (auto& Hazard : Hazards)
    {
        if (Hazard.Visual.IsValid()) Hazard.Visual->DestroyComponent();
        for (auto& Support : Hazard.Supports) if (Support.IsValid()) Support->DestroyComponent();
    }
    Hazards.Empty();
    for (UStaticMeshComponent* Mesh : EscapeMeshes) if (Mesh) Mesh->DestroyComponent();
    for (UPointLightComponent* Light : EscapeLights) if (Light) Light->DestroyComponent();
    EscapeMeshes.Empty(); EscapeLights.Empty(); EscapeGate.Empty(); EscapeGateBases.Empty();
    Escaping = false; EscapeEntrance = 0; EscapeExit = 0;
    for (auto& M : Runner::EscapeMovedInstances)
        if (M.Component.IsValid()) M.Component->UpdateInstanceTransform(M.Index,M.Local,false,true,true);
    Runner::EscapeMovedInstances.Empty();
    for (auto& Actor : Runner::LoopActors)
        if (Actor.IsValid())
        {
            FVector P = Actor->GetActorLocation();
            P.X = FMath::Fmod(P.X + 3000.f, Runner::SceneLoopLength) - 3000.f;
            Actor->SetActorLocation(P);
        }
    for (auto& Motion : Runner::Wildlife)
    {
        Motion.Origin.X = FMath::Fmod(Motion.Origin.X + 3000.f, Runner::SceneLoopLength) - 3000.f;
        Motion.WalkTime = 0;
    }
    for (auto& Terrain : Runner::LoopTerrain)
        if (Terrain.IsValid())
        {
            FVector P = Terrain->GetActorLocation(); P.X = FMath::Fmod(P.X, Runner::SceneLoopLength * 2.f); Terrain->SetActorLocation(P);
        }
    Runner::LastFootstepIndex = -1;
    Distance = 0; Elapsed = 0; Coins = 0; Score = 0; Lane = 0; Runner::IntroTrapIndex = 0; Runner::TrapRowIndex = 0;
    Lateral = 0; Height = 0; VerticalSpeed = 0; SlideTime = 0;
    DemonX = -597.5f; Pursuit = .05f; Health = 3; RunHeld = true; Invulnerability = 0; HitFlash = 0;
    Speed = Runner::StartSpeed; NextRow = Runner::StartSpeed * 3.5f;
    Dead = false; Won = false; Paused = false; Running = true;
    Prompt.Empty();
    Runner::Dusk=0; Runner::UpdateMood(0,0,true);
    if (Runner::Music.IsValid()) { Runner::Music->SetSound(LoadObject<USoundBase>(nullptr,TEXT("/Game/ArabianRunner/Audio/DesertChaseSuspense.DesertChaseSuspense"))); Runner::Music->SetVolumeMultiplier(.23f); Runner::Music->Play(); }
    if (AnimationMesh) AnimationMesh->bPauseAnims = false;
    LastBlockedLane = 2;
    SpawnRow();
    SetActorLocation(FVector::ZeroVector);
    Random.Initialize(FMath::Rand());
    PlayPose(Art ? Art->Run.LoadSynchronous() : nullptr, true);
}

void ARunnerPawn::TogglePause()
{
    if (!Running || Dead) return;
    Paused = !Paused;
    if (AnimationMesh) AnimationMesh->bPauseAnims = Paused;
}
void ARunnerPawn::Left() { if (Running && !Paused && !Dead) Lane = FMath::Max(-1, Lane - 1); }
void ARunnerPawn::Right() { if (Running && !Paused && !Dead) Lane = FMath::Min(1, Lane + 1); }

void ARunnerPawn::PlayPose(UAnimSequence* Animation, bool Loop)
{
    if (Animation && AnimationMesh && AnimationMesh->GetSkeletalMeshAsset())
    {
        AnimationMesh->bPauseAnims = false;
        AnimationMesh->PlayAnimation(Animation, Loop);
        const float Duration = Art && Animation == Art->Jump.Get() ? .75f : (Art && Animation == Art->Slide.Get() ? .95f : 0.f);
        if (Duration > 0) AnimationMesh->SetPlayRate(Animation->GetPlayLength() / Duration);
        else AnimationMesh->SetPlayRate(FMath::Clamp(Speed / Runner::StartSpeed * 1.25f, 1.25f, 2.f));
    }
}

void ARunnerPawn::JumpAction()
{
    if (!Running || Paused || Dead || Escaping || Height > 2) return;
    SlideTime = 0;
    VerticalSpeed = Runner::JumpImpulse;
    Height = 3;
    PlayPose(Art ? Art->Jump.LoadSynchronous() : nullptr, false);
}

void ARunnerPawn::SlideAction()
{
    if (!Running || Paused || Dead || Escaping) return;
    if (Height > 2) { VerticalSpeed = FMath::Min(VerticalSpeed, -2000.f); return; }
    SlideTime = .95f;
    PlayPose(Art ? Art->Slide.LoadSynchronous() : nullptr, false);
}

void ARunnerPawn::Tick(float Dt)
{
    Super::Tick(Dt);
    // The pursuer has its own skeletal tick; stopping the pawn tick alone
    // does not stop the creature's looping run animation.
    if (Runner::Creature.IsValid())
        if (auto* CreatureMesh = Runner::Creature->FindComponentByClass<USkeletalMeshComponent>())
            CreatureMesh->bPauseAnims = Paused || Dead || !Running || (Escaping && Distance >= EscapeEntrance + 150.f);
    if (Runner::Breathing.IsValid())
    {
        Runner::Breathing->SetVolumeMultiplier(Paused || Won || Dead || !Running || Escaping ? 0.f : .32f+Pursuit*.5f);
        if (Running && !Paused && !Dead && !Won && !Runner::Breathing->IsPlaying()) Runner::Breathing->Play();
    }
    if (Runner::Heartbeat.IsValid())
    {
        Runner::Heartbeat->SetVolumeMultiplier(Paused || Won || Dead || !Running || Escaping ? 0.f : .12f+Pursuit*.24f);
        Runner::Heartbeat->SetPitchMultiplier(1.f+Pursuit*.5f);
        if (Running && !Paused && !Dead && !Won && !Runner::Heartbeat->IsPlaying()) Runner::Heartbeat->Play();
    }
    if (Runner::Music.IsValid() && Running && !Paused && !Won && !Dead) Runner::Music->SetVolumeMultiplier(.23f*(1-.5f*HitFlash));
    if (!Running && !Dead && !Won)
    {
        Runner::MenuTime+=Dt;
        Camera->SetRelativeLocation(FVector(-1550+FMath::Sin(Runner::MenuTime*.15f)*55,-950,450));
        Camera->SetRelativeRotation(FRotator(-6,-6+FMath::Sin(Runner::MenuTime*.12f)*.7f,0)); Camera->FieldOfView=65;
    }
    if (Paused || Won) return;
    DemonPhase += Dt;
    UpdateDemon(Dt);
    if (!Running || Dead) return;
    Runner::UpdateMood(Dt,Coins);
    // Limit simulation substeps to retain collision checks during frame hitches.
    const float FrameStartDistance = Distance;
    const float FrameStartLateral = Lateral;
    float Remaining = FMath::Min(Dt, .25f);
    while (Remaining > SMALL_NUMBER)
    {
        float Step = FMath::Min(Remaining, 1.f / 120);
        Remaining -= Step;
        const float PreviousDistance = Distance;
        const float PreviousLateral = Lateral;
        const float PreviousHeight = Height;
        Elapsed += Step;
        Speed = Escaping ? FMath::FInterpTo(Speed,2800.f,Step,2.f) : RunHeld ? FMath::Min(Runner::MaxSpeed, Runner::StartSpeed + Elapsed * 45) : 0.f;
        if (Escaping) Lane = 0;
        Distance += Speed * Step;
        Lateral = FMath::FInterpTo(Lateral, Lane * Runner::LaneWidth, Step, 15);
        if (Height > 0 || VerticalSpeed > 0)
        {
            VerticalSpeed -= Runner::Gravity * Step;
            Height += VerticalSpeed * Step;
            if (Height <= 0)
            {
                Height = 0; VerticalSpeed = 0;
                PlayPose(Art ? Art->Run.LoadSynchronous() : nullptr, true);
            }
        }
        if (SlideTime > 0)
        {
            SlideTime -= Step;
            if (SlideTime <= 0)
            {
                FCollisionQueryParams StandQuery(SCENE_QUERY_STAT(RunnerStandClearance), true);
                if (ExplorerActor) StandQuery.AddIgnoredActor(ExplorerActor);
                for (const auto& H : Hazards)
                {
                    if (H.Visual.IsValid()) StandQuery.AddIgnoredComponent(H.Visual.Get());
                    for (const auto& Support : H.Supports) if (Support.IsValid()) StandQuery.AddIgnoredComponent(Support.Get());
                }
                const FVector StandCenter(Distance, Lateral, Height + 94.f + Runner::GroundHeight(Distance, Lateral));
                if (GetWorld()->OverlapBlockingTestByChannel(StandCenter, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(42.f, 92.f), StandQuery))
                {
                    SlideTime = .05f;
                    if (AnimationMesh && Art && Art->Slide.Get())
                    {
                        AnimationMesh->SetPosition(Art->Slide.Get()->GetPlayLength() * .5f, false);
                        AnimationMesh->bPauseAnims = true;
                    }
                }
                else PlayPose(Art ? Art->Run.LoadSynchronous() : nullptr, true);
            }
        }
        Invulnerability = FMath::Max(0.f, Invulnerability - Step);
        HitFlash = FMath::Max(0.f, HitFlash - Step);
        Pursuit = RunHeld ? FMath::Max(.05f+(3-Health)*.30f, Pursuit - Step * .005f) : 1.f;
        if (!Escaping && Pursuit >= .98f)
        {
            Prompt = TEXT("KEEP RUNNING - THE JINN CAUGHT YOU");
            EndRun();
            break;
        }
        // Sweep the full player volume, including lateral and jump movement.
        // Do not let kinematic forward motion teleport through solid scenery.
        const bool Sliding = SlideTime > 0;
        const float HalfHeight = Sliding ? 55.f : 92.f;
        const float Center = Sliding ? 57.f : 94.f;
        const FVector From(PreviousDistance, PreviousLateral, PreviousHeight + Center + Runner::GroundHeight(PreviousDistance, PreviousLateral));
        const FVector To(Distance, Lateral, Height + Center + Runner::GroundHeight(Distance, Lateral));
        FCollisionQueryParams Query(SCENE_QUERY_STAT(RunnerSolidSweep), true);
        if (ExplorerActor) Query.AddIgnoredActor(ExplorerActor);
        for (const auto& H : Hazards)
        {
            if (H.Visual.IsValid()) Query.AddIgnoredComponent(H.Visual.Get());
            for (const auto& Support : H.Supports) if (Support.IsValid()) Query.AddIgnoredComponent(Support.Get());
        }
        const FCollisionShape Shape = FCollisionShape::MakeCapsule(42.f, HalfHeight);
        FHitResult Contact;
        if (!Escaping && GetWorld()->SweepSingleByChannel(Contact, From, To, FQuat::Identity, ECC_Pawn, Shape, Query))
        {
#if WITH_EDITOR
            static double LastCollisionLog = -100;
            if (Elapsed - LastCollisionLog > 1.f || Elapsed < LastCollisionLog)
            {
                UE_LOG(LogTemp, Display, TEXT("RunnerSweep blocked by %s at %.0f normal %s"), Contact.GetActor() ? *Contact.GetActor()->GetName() : TEXT("unknown"), Distance, *Contact.Normal.ToString());
                LastCollisionLog = Elapsed;
            }
#endif
            FVector Safe = FMath::Lerp(From, To, FMath::Max(0.f, Contact.Time - .002f));
            bool SteppedUp = false;
            // Cross low stones and pavement lips without getting stuck on floor
            // contact. A full-volume clearance test prevents stepping through walls.
            const FVector StepUp(0, 0, 35.f);
            FHitResult Across, Down;
            if (Height < 8.f && VerticalSpeed <= 0 && Contact.GetActor() != this && !GetWorld()->OverlapBlockingTestByChannel(From + StepUp, FQuat::Identity, ECC_Pawn, Shape, Query) &&
                !GetWorld()->SweepSingleByChannel(Across, From + StepUp, To + StepUp, FQuat::Identity, ECC_Pawn, Shape, Query))
            {
                if (GetWorld()->SweepSingleByChannel(Down, To + StepUp, To - FVector(0, 0, 8), FQuat::Identity, ECC_Pawn, Shape, Query) && Down.Normal.Z > .55f)
                {
                    Safe = Down.Location + FVector(0, 0, 4.f);
                    SteppedUp = true;
                }
            }
            if (!SteppedUp)
            {
                const FVector Tangent = FVector::VectorPlaneProject(To - Safe, Contact.Normal);
                FHitResult SlideContact;
                if (!GetWorld()->SweepSingleByChannel(SlideContact, Safe, Safe + Tangent, FQuat::Identity, ECC_Pawn, Shape, Query)) Safe += Tangent;
            }
            Distance = FMath::Max(PreviousDistance, Safe.X);
            Lateral = Safe.Y;
            Height = FMath::Max(0.f, Safe.Z - Center - Runner::GroundHeight(Distance, Lateral));
            if (FMath::Abs(Contact.Normal.Z) > .5f) VerticalSpeed = 0;
            if (!Escaping && !SteppedUp && Contact.Normal.X < -.3f && Distance - PreviousDistance < Speed * Step * .1f)
            {
                Prompt = TEXT("THE JINN CAUGHT YOU"); EndRun();
            }
        }
        const float Advance = FMath::Max(0.f, Distance - PreviousDistance);
        SetActorLocation(FVector(Distance, 0, Runner::GroundHeight(Distance, Lateral)));
        if (!Escaping && Distance >= NextRow) SpawnRow();
        if (!Escaping) UpdateHazards(Step, Advance);
        if (Escaping && Distance >= EscapeExit) WinRun();
        if (Won) break;
        const int32 PassedCheckpoint = FMath::FloorToInt(Distance / 40000.f);
        if (!Escaping && !Dead && PassedCheckpoint > FMath::FloorToInt(PreviousDistance / 40000.f) && Coins < PassedCheckpoint * 20)
        {
            Prompt = FString::Printf(TEXT("COIN TRIBUTE MISSED: %d / %d"), Coins, PassedCheckpoint * 20);
            EndRun();
        }
        if (Dead) break;
    }
    Score = FMath::FloorToInt(Distance / 100) + Coins * 25;
    SetActorLocation(FVector(Distance, 0, Runner::GroundHeight(Distance, Lateral)));
    Explorer->SetRelativeLocation(FVector(0, Lateral, Height + (SlideTime > 0 ? -35 : 0)));
    const float Bob = Height < 8 && SlideTime <= 0 ? FMath::Sin(Elapsed * 14.f) * .8f : 0.f;
    const float Pressure=FMath::Clamp((Pursuit-.05f)/.6f,0.f,1.f);
    // A short, damage-triggered glance reveals the creature, then returns
    // before the next well-spaced trap. Normal view stays close to eye level.
    const float Glance=Escaping ? 0.f : FMath::Clamp((HitFlash-.65f)/.35f,0.f,1.f);
    Camera->SetRelativeLocation(FVector(-720+Pressure*70+Glance*460,Lateral*.65f+125,145+Height*.1f+Bob*1.6f+HitFlash*4.f*FMath::Sin(Elapsed*27.f)));
    if (Runner::Lantern.IsValid()) Runner::Lantern->SetRelativeLocation(FVector(90,Lateral,160+Height*.2f));
    if (Escaping) UpdateDemon(0);
    const float Bank=FMath::Clamp((Lateral-FrameStartLateral)/FMath::Max(.01f,Dt)*-.0017f,-1.5f,1.5f);
    Camera->SetRelativeRotation(FRotator(-4.5f,FMath::Lerp(-9.f,-135.f,Glance),Bank+Pressure*.3f*FMath::Sin(Elapsed*4.f)+HitFlash*.5f*FMath::Sin(Elapsed*23.f)));
    Camera->FieldOfView=FMath::FInterpTo(Camera->FieldOfView,78+FMath::Max(0.f,Speed-Runner::StartSpeed)/400+Glance*5,Dt,5);
    for (UStaticMeshComponent* Floor : Floors)
    {
        FVector P = Floor->GetRelativeLocation();
        P.X -= Distance - FrameStartDistance;
        if (P.X < -18000) P.X += 48000;
        Floor->SetRelativeLocation(P);
    }
    if (AnimationMesh && Height <= 0 && SlideTime <= 0) AnimationMesh->bPauseAnims = !RunHeld || Dead;
    if (Escaping)
    {
        const float Closure=FMath::Clamp((Distance-EscapeEntrance-800.f)/1400.f,0.f,1.f);
        for (int32 I=0; I<EscapeGate.Num(); ++I)
            if (EscapeGate[I]) EscapeGate[I]->SetWorldLocation(EscapeGateBases[I]+FVector(0,0,(1-Closure)*1050.f));
    }
    UpdateScenery();
    for (auto& Motion : Runner::Wildlife)
    {
        AActor* Animal = Motion.Actor.Get();
        if (!Animal) continue;
        const float Shift = Animal->GetActorLocation().X - Motion.Origin.X;
        if (FMath::Abs(Shift) > Runner::SceneLoopLength * .5f)
            Motion.Origin.X += FMath::RoundToFloat(Shift / Runner::SceneLoopLength) * Runner::SceneLoopLength;
        FVector Position = Motion.Origin;
        float Yaw = 0;
        if (Motion.Flying)
        {
            const float T = Elapsed * .15f + Motion.Phase;
            Position += FVector(FMath::Sin(T) * 2000.f, FMath::Cos(T * 1.17f) * 2300.f, FMath::Sin(T * .7f) * 140.f);
            Yaw = FMath::RadiansToDegrees(FMath::Atan2(-1.17f * 2300.f * FMath::Sin(T * 1.17f), 2000.f * FMath::Cos(T)));
        }
        else
        {
            const bool Walking = FMath::Fmod(Elapsed + Motion.Phase * 3.f, 25.f) > 7.f;
            if (Walking) Motion.WalkTime += FMath::Min(Dt, .25f);
            const float T = Motion.Phase + Motion.WalkTime * .15f;
            Position += FVector(FMath::Cos(T) * 330.f, FMath::Sin(T) * 220.f, 0);
            Position.Z += Runner::GroundHeight(Position.X, Position.Y) - Runner::GroundHeight(Motion.Origin.X, Motion.Origin.Y);
            Yaw = FMath::RadiansToDegrees(FMath::Atan2(220.f * FMath::Cos(T), -330.f * FMath::Sin(T)));
            if (Walking != Motion.WasWalking)
            {
                if (auto* Mesh = Animal->FindComponentByClass<USkeletalMeshComponent>())
                {
                    UAnimSequence* Animation = LoadObject<UAnimSequence>(nullptr, Walking ? TEXT("/Game/Wildlife/Deer/Deer_Rig/SkeletalMeshes/Deer_RigDeerWalk.Deer_RigDeerWalk") : TEXT("/Game/Wildlife/Deer/Deer_Rig/SkeletalMeshes/Deer_RigDeerIdle.Deer_RigDeerIdle"));
                    if (Animation) Mesh->PlayAnimation(Animation, true);
                }
                Motion.WasWalking = Walking;
            }
        }
        if (!Motion.Flying)
        {
            FCollisionQueryParams AnimalQuery(SCENE_QUERY_STAT(RunnerWildlifeAvoidance), true, Animal);
            FHitResult AnimalContact;
            const FVector Offset(0, 0, 80);
            if (GetWorld()->SweepSingleByChannel(AnimalContact, Animal->GetActorLocation() + Offset, Position + Offset, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(45.f, 70.f), AnimalQuery))
            {
                Position = Animal->GetActorLocation();
                Motion.Phase += FMath::Min(Dt, .1f) * .2f;
                Yaw += 90.f;
            }
        }
        Animal->SetActorLocation(Position);
        if (Animal->ActorHasTag(TEXT("AR_FacingY"))) Yaw -= 90.f;
        Animal->SetActorRotation(FRotator(0, Yaw, 0));
    }
}

void ARunnerPawn::SpawnRow()
{
    const float Ahead = Speed * Runner::WarningLead + 1600;
    const float Difficulty = FMath::Clamp((Elapsed - 18.f) / 75.f, 0.f, 1.f);
    // The clear corridor moves at most one lane between rows.
    int32 SafeLane = Random.RandRange(-1, 1);
    if (FMath::Abs(SafeLane - LastBlockedLane) > 1) SafeLane = 0;
    LastBlockedLane = SafeLane;
    const bool DoubleTrap = Elapsed > 18 && Random.FRand() < .35f + Difficulty * .20f;
    int32 FirstBlocked = (SafeLane + 1 + Random.RandRange(0, 1) + 3) % 3 - 1;
    if (FirstBlocked == SafeLane) FirstBlocked = SafeLane == 1 ? 0 : 1;
    auto AddTrap = [&](int32 Blocked, int32 Kind)
    {
    FRunnerHazard Hazard;
    Hazard.Kind = Kind; Hazard.Lane = Blocked; Hazard.X = Ahead;
    Hazard.WarningTime = Kind == 2 ? 1.35f : 0;
    Hazard.AnchorX = Ahead;
    auto TrapMesh = [](const TCHAR* Name)
    {
        return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/ArabianRunner/Traps/%s.%s"), Name, Name));
    };
    const FVector Ground(Ahead, Blocked * Runner::LaneWidth, 0);
    if (Kind == 0)
    {
        Hazard.Visual = AddMesh(TrapMesh(TEXT("SM_Trap_RetractingSpikes")), Ground + FVector(0, 0, 10), FVector(1, 1, .01f));
        Hazard.Supports.Add(AddMesh(TrapMesh(TEXT("SM_Trap_SpikeCassette")), Ground - FVector(0, 0, 18), FVector(1)));
    }
    else if (Kind == 1)
    {
        Hazard.Visual = AddMesh(TrapMesh(TEXT("SM_Trap_DropGate")), Ground + FVector(0, 0, 285), FVector(1, .55f, 1));
        Hazard.Supports.Add(AddMesh(TrapMesh(TEXT("SM_Trap_CounterweightFrame")), Ground, FVector(1, .48f, 1)));
    }
    else if (Kind == 4)
    {
        Hazard.Visual = AddMesh(TrapMesh(TEXT("SM_Trap_CrescentPendulum")), Ground + FVector(0, 0, 416), FVector(1));
        Hazard.Supports.Add(AddMesh(TrapMesh(TEXT("SM_Trap_PendulumPortal")), Ground, FVector(1, .48f, 1)));
    }
    else
    {
        Hazard.Visual = AddMesh(TrapMesh(TEXT("SM_Trap_DartVolley")), Ground + FVector(0, 0, 99), FVector(1));
        Hazard.Visual->SetVisibility(false);
        Hazard.Supports.Add(AddMesh(TrapMesh(TEXT("SM_Trap_DartBattery")), Ground, FVector(1)));
        Hazard.Supports.Add(AddMesh(TrapMesh(TEXT("SM_Trap_WarningPlate")), Ground - FVector(170, 0, 0), FVector(1)));
    }
    // Frames and moving gates have genuine solid collision, not just score tests.
    if (Kind == 1 || Kind == 4) Runner::EnableSolid(Hazard.Visual.Get());
    if (Kind != 0)
        for (int32 SupportIndex = 0; SupportIndex < Hazard.Supports.Num(); ++SupportIndex)
            if (!(Kind == 2 && SupportIndex == 1)) Runner::EnableSolid(Hazard.Supports[SupportIndex].Get());
    Hazards.Add(Hazard);
    };
    auto PickKind = [&]()
    {
        const int32 Kinds[] = {0, 1, 2, 4};
        // Introduce all four mechanisms early, before mixing two-lane patterns.
        const int32 Index = Runner::IntroTrapIndex < 4 ? Runner::IntroTrapIndex++ : Random.RandRange(0, 3);
        return Kinds[Index];
    };
    const bool ActionWave = Elapsed > 30.f && (++Runner::TrapRowIndex % 6 == 0);
    if (ActionWave)
    {
        const int32 WaveKind = Random.RandRange(0, 1);
        for (int32 WaveLane = -1; WaveLane <= 1; ++WaveLane) AddTrap(WaveLane, WaveKind);
    }
    else
    {
        AddTrap(FirstBlocked, PickKind());
        if (DoubleTrap)
            for (int32 Other = -1; Other <= 1; ++Other)
                if (Other != SafeLane && Other != FirstBlocked) AddTrap(Other, PickKind());
    }
    // Four clear-lane pickups plus optional, offset side-lane pairs.
    // Side pickups sit away from the mechanism's strike plane and require
    // at most one lane change, rather than unavoidable cross-track jumps.
    const int32 SideLane = SafeLane == 0 ? (Random.RandRange(0,1) ? 1 : -1) : 0;
    for (int32 I = 0; I < 12; ++I)
    {
        const bool Side = I < 2 || I >= 10;
        const float Offset = I < 2 ? -Speed * .38f + I * 190.f :
                             I >= 10 ? Speed * .38f + (I-10) * 190.f : (I-5.5f)*190.f;
        FRunnerHazard Coin;
        Coin.Kind = 3; Coin.Lane = Side ? SideLane : SafeLane;
        Coin.X = Ahead + Offset + Random.FRandRange(-35.f,35.f);
        const float Y = Coin.Lane * Runner::LaneWidth + Random.FRandRange(-24.f,24.f);
        Coin.Visual = AddMesh(Sphere, FVector(Coin.X,Y,105), FVector(.34f,.10f,.34f),
                             Art ? Art->Gold.LoadSynchronous() : nullptr);
        Hazards.Add(Coin);
    }
    // Dodge rows keep a clear lane; occasional full-width waves require jump or slide.
    NextRow = Distance + Speed * Random.FRandRange(2.2f - Difficulty * .35f, 2.7f - Difficulty * .45f);
}

void ARunnerPawn::UpdateHazards(float Dt, float Advance)
{
    for (int32 I = Hazards.Num() - 1; I >= 0; --I)
    {
        auto& H = Hazards[I];
        H.Age += Dt;
        float Travel = Advance;
        H.AnchorX -= Advance;
        if (H.Kind == 2)
        {
            // The launcher's wind-up is visible for 1.35s; flight then has a fixed
            // world velocity, independent of the runner's current acceleration.
            if (H.Age >= H.WarningTime) Travel += 1800.f * Dt;
            if (H.Visual.IsValid()) H.Visual->SetVisibility(H.Age >= H.WarningTime);
            if (H.Supports.Num() > 1 && H.Supports[1].IsValid())
                H.Supports[1]->SetVisibility(H.Age < H.WarningTime && FMath::Fmod(H.Age, .3f) < .22f);
        }
        for (auto& Support : H.Supports)
            if (Support.IsValid()) Support->AddRelativeLocation(FVector(-Advance, 0, 0));
        const float PreviousX = H.X;
        H.X -= Travel;
        const float CueVolume = FMath::Clamp(1.f - FMath::Abs(H.X) / 10000.f, 0.f, 1.f) * .27f;
        const FVector SoundPosition = GetActorLocation() + FVector(H.X, H.Lane * Runner::LaneWidth, 100);
        if (H.Kind == 0 && PreviousX / Speed > 2.f && H.X / Speed <= 2.f)
            Runner::PlayCue(GetWorld(), TEXT("StoneMechanism"), SoundPosition, CueVolume);
        if (H.Kind == 1 && PreviousX / Speed > 2.1f && H.X / Speed <= 2.1f)
            Runner::PlayCue(GetWorld(), TEXT("StoneMechanism"), SoundPosition, CueVolume, .75f);
        if (H.Visual.IsValid())
        {
            FVector P = H.Visual->GetRelativeLocation(); P.X -= Travel;
            if (H.Kind == 0)
            {
                const float Extension = FMath::Clamp((2.f - H.X / Speed) / .35f, .01f, 1.f);
                H.Visual->SetRelativeScale3D(FVector(1, 1, Extension));
                if (Extension > .5f && H.Visual->GetCollisionEnabled() == ECollisionEnabled::NoCollision) Runner::EnableSolid(H.Visual.Get());
            }
            if (H.Kind == 1) P.Z = 125.f + 160.f * FMath::Clamp((H.X / Speed - 1.6f) / .5f, 0.f, 1.f);
            if (H.Kind == 4) H.Visual->SetRelativeRotation(FRotator(0, 0, 18.f * FMath::Sin(H.Age * 3.8f)));
            if (H.Kind == 3) P.Z = 105 + FMath::Sin(Elapsed * 4 + I) * 8;
            H.Visual->SetRelativeLocation(P);
            if (H.Kind == 3) H.Visual->AddLocalRotation(FRotator(0, Dt * 90, 0));
        }
        // Swept X interval prevents tunnelling at high speed and low framerate.
        const float CollisionHalfDepth = H.Kind == 0 ? 105.f : 75.f;
        if (!H.Resolved && PreviousX >= -CollisionHalfDepth && H.X <= CollisionHalfDepth)
        {
            const bool SameLane = FMath::Abs(Lateral - H.Lane * Runner::LaneWidth) < 105;
            if (SameLane)
            {
                if (H.Kind == 3)
                {
                    ++Coins;
                    if (H.Visual.IsValid()) H.Visual->SetVisibility(false);
                    if (Coins >= Runner::WinCoins)
                    {
                        H.Resolved = true;
                        BeginEscape();
                        return;
                    }
                }
                else
                {
                    const bool Cleared = (H.Kind == 0 && Height > 125) ||
                        (H.Kind == 1 && SlideTime > 0 && Height < 15) ||
                        (H.Kind == 2 && (Height > 120 || SlideTime > 0));
                    if (!Cleared) Hit();
                }
            }
            H.Resolved = true;
        }
        if (H.X < -1800 && (H.Kind != 2 || H.AnchorX < -1800))
        {
            if (H.Visual.IsValid()) H.Visual->DestroyComponent();
            for (auto& Support : H.Supports) if (Support.IsValid()) Support->DestroyComponent();
            Hazards.RemoveAtSwap(I);
        }
    }
}

int32 ARunnerPawn::GetWarningLane() const
{
    for (const auto& H : Hazards)
        if (H.Kind == 2 && !H.Resolved && H.X > 0) return H.Lane;
    return 9;
}

FString ARunnerPawn::GetTrapCue() const
{
    const FRunnerHazard* Nearest = nullptr;
    float Soonest = 10.f;
    for (const auto& Hazard : Hazards)
    {
        if (Hazard.Kind == 3 || Hazard.Resolved || Hazard.X < 0) continue;
        const float Wait = Hazard.Kind == 2 ? FMath::Max(0.f, Hazard.WarningTime - Hazard.Age) : 0.f;
        const float Eta = (Hazard.X + (Hazard.Kind == 2 ? 1800.f * Wait : 0.f)) / (Speed + (Hazard.Kind == 2 ? 1800.f : 0.f));
        if (Eta < Soonest) { Soonest = Eta; Nearest = &Hazard; }
    }
    if (!Nearest || Soonest > 3.3f) return FString();
    const TCHAR* LaneName = Nearest->Lane < 0 ? TEXT("LEFT") : Nearest->Lane > 0 ? TEXT("RIGHT") : TEXT("CENTER");
    const TCHAR* Action = Nearest->Kind == 0 ? TEXT("SPIKES - JUMP") : Nearest->Kind == 1 ? TEXT("DROP GATE - SLIDE") : Nearest->Kind == 4 ? TEXT("PENDULUM - CHANGE LANE") : TEXT("DARTS - DODGE OR DUCK");
    return FString::Printf(TEXT("%s: %s"), LaneName, Action);
}

void ARunnerPawn::Hit()
{
    if (Invulnerability > 0 || Dead || Won || Escaping) return;
    Health = FMath::Max(0, Health - 1);
    Pursuit = FMath::Min(.95f, .05f + (3-Health)*.30f);
    Runner::PlayCue(GetWorld(),TEXT("JinnLunge"),GetActorLocation(),.95f,.9f);
    HitFlash = 1.f;
    Invulnerability = 1.f;
    if (Health <= 0) { Prompt = TEXT("YOUR BONES ARE BROKEN"); EndRun(); }
}

void ARunnerPawn::BeginEscape()
{
    if (Escaping || Won || Dead) return;
    Escaping = true;
    EscapeEntrance = Distance + 11000.f;
    EscapeExit = EscapeEntrance + 3000.f;
    Lane = 0; RunHeld = true; SlideTime = 0; VerticalSpeed = 0; Height = 0;
    // Make the temporary finale corridor clear of scene instances, restoring
    // their original local transforms on replay. Foliage density is retained.
    TArray<AActor*> Actors;
    UGameplayStatics::GetAllActorsOfClass(GetWorld(),AActor::StaticClass(),Actors);
    const FBox Corridor(FVector(EscapeEntrance-3000,-650,-100),FVector(EscapeExit+2000,650,1000));
    for (AActor* A : Actors)
    {
        if (A==this) continue;
        TArray<UInstancedStaticMeshComponent*> Components; A->GetComponents<UInstancedStaticMeshComponent>(Components);
        for (auto* C : Components)
        {
            if (!C->GetStaticMesh()) continue;
            bool Changed=false;
            for (int32 I=0; I<C->GetInstanceCount(); ++I)
            {
                FTransform T; C->GetInstanceTransform(I,T,true);
                const FBox B=C->GetStaticMesh()->GetBoundingBox().TransformBy(T.ToMatrixWithScale());
                if (!B.Intersect(Corridor)) continue;
                FTransform Local; C->GetInstanceTransform(I,Local,false);
                Runner::EscapeMovedInstances.Add({C,I,Local});
                FVector P=T.GetLocation(); const float OldGround=Runner::GroundHeight(P.X,P.Y);
                P.Y += P.Y>=0 ? 800.f-B.Min.Y : -800.f-B.Max.Y;
                P.Z += Runner::GroundHeight(P.X,P.Y)-OldGround;
                T.SetLocation(P); C->UpdateInstanceTransform(I,T,true,false,true); Changed=true;
            }
            if (Changed) C->MarkRenderStateDirty();
        }
    }

    HitFlash = 0; Prompt = TEXT("ESCAPE THROUGH THE TUNNEL");
    PlayPose(Art ? Art->Run.LoadSynchronous() : nullptr,true);
    for (auto& H : Hazards)
    {
        if (H.Visual.IsValid()) { H.Visual->SetVisibility(false); H.Visual->SetCollisionEnabled(ECollisionEnabled::NoCollision); }
        for (auto& Support : H.Supports) if (Support.IsValid()) { Support->SetVisibility(false); Support->SetCollisionEnabled(ECollisionEnabled::NoCollision); }
    }
    auto* Vault = LoadObject<UStaticMesh>(nullptr,TEXT("/Game/ArabianRunner/Escape/SM_EscapeVault.SM_EscapeVault"));
    auto* Cube = LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cube.Cube"));
    auto* Stone = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/ArabianRunner/Materials/M_ArabianMasonry_0.M_ArabianMasonry_0"));
    auto* Iron = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/ArabianRunner/Traps/M_Trap_Iron.M_Trap_Iron"));
    auto FixedMesh = [&](UStaticMesh* Mesh,FVector World,FVector Scale,UMaterialInterface* Mat)
    {
        auto* C = AddMesh(Mesh,FVector::ZeroVector,Scale,Mat);
        C->SetAbsolute(true,false,false); C->SetWorldLocation(World); EscapeMeshes.Add(C); return C;
    };
    for (int32 I=0; I<7; ++I)
    {
        FixedMesh(Vault,FVector(EscapeEntrance+I*2400,0,-5),FVector(1),Stone);
        FixedMesh(Vault,FVector(EscapeEntrance+I*2400,0,-5),FVector(.04f,.98f,.98f),Stone);
        for (int32 Side : {-1,1})
        {
            const FVector Lamp(EscapeEntrance+I*2400+1000,Side*480.f,290);
            FixedMesh(Cube,Lamp-FVector(0,0,40),FVector(.3f,.3f,.8f),Iron);
            FixedMesh(Sphere,Lamp+FVector(0,0,18),FVector(.14f,.14f,.38f),Art ? Art->Gold.LoadSynchronous() : nullptr);
            auto* Light=NewObject<UPointLightComponent>(this); AddInstanceComponent(Light);
            Light->SetupAttachment(RootComponent); Light->SetMobility(EComponentMobility::Movable);
            Light->SetAbsolute(true,false,false); Light->SetIntensity(3500.f); Light->SetAttenuationRadius(1500.f);
            Light->SetLightColor(FLinearColor(1.f,.48f,.15f)); Light->SetCastShadows(false); Light->RegisterComponent(); Light->SetWorldLocation(Lamp+FVector(0,-Side*70.f,25)); EscapeLights.Add(Light);
        }
    }
    // A full-width portcullis drops only after runner AND camera are inside.
    for (int32 I=-8; I<=8; ++I)
    {
        const FVector Base(EscapeEntrance+80,I*65.f,425.f);
        auto* Bar=FixedMesh(Cube,Base+FVector(0,0,1050),FVector(.22f,.12f,8.5f),Iron);
        EscapeGate.Add(Bar); EscapeGateBases.Add(Base);
    }
    for (int32 I=0; I<3; ++I)
    {
        const FVector Base(EscapeEntrance+80,0,100.f+I*300.f);
        auto* Bar=FixedMesh(Cube,Base+FVector(0,0,1050),FVector(.26f,11.2f,.16f),Iron);
        EscapeGate.Add(Bar); EscapeGateBases.Add(Base);
    }
}

void ARunnerPawn::WinRun()
{
    if (Won || Dead) return;
    Prompt = TEXT("YOU WON");
    EndRun(); // Persist final score and freeze both skeletal animations.
    Dead = false;
    Won = true;
}

void ARunnerPawn::EndRun()
{
    if (Won) return;
    if (Prompt.IsEmpty()) Prompt = TEXT("THE JINN FOUND YOU");
    Dead = true; Running = false;
    if (Runner::Creature.IsValid())
        if (auto* CreatureMesh = Runner::Creature->FindComponentByClass<USkeletalMeshComponent>())
            CreatureMesh->bPauseAnims = true;
    if (AnimationMesh) AnimationMesh->bPauseAnims = true;
    Score = FMath::FloorToInt(Distance / 100) + Coins * 25;
    if (Score > Best)
    {
        Best = Score;
        auto* Saved = Cast<URunnerSave>(UGameplayStatics::CreateSaveGameObject(URunnerSave::StaticClass()));
        Saved->BestScore = Best;
        UGameplayStatics::SaveGameToSlot(Saved, Runner::SaveSlot, 0);
    }
}

void ARunnerPawn::UpdateScenery()
{
    for (auto& Terrain : Runner::LoopTerrain)
        if (Terrain.IsValid() && Terrain->GetActorLocation().X + 53000.f < Distance)
        {
            FVector P = Terrain->GetActorLocation(); P.X += Runner::SceneLoopLength * 2.f; Terrain->SetActorLocation(P);
        }
    if (Runner::SceneryOwner == this)
        for (auto& Actor : Runner::LoopActors)
            if (Actor.IsValid())
            {
                FVector P = Actor->GetActorLocation();
                if (P.X < Distance - 8000.f)
                {
                    P.X += Runner::SceneLoopLength;
                    Actor->SetActorLocation(P);
                }
            }
    if (Scenery.IsEmpty()) return;
    if (FMath::Abs(Distance - SceneryOrigin) < 1600)
    {
        for (UInstancedStaticMeshComponent* Instances : Scenery) Instances->SetRelativeLocation(FVector(-(Distance - SceneryOrigin), 0, 0));
        return;
    }
    SceneryOrigin = Distance;
    for (UInstancedStaticMeshComponent* Instances : Scenery) { Instances->ClearInstances(); Instances->SetRelativeLocation(FVector::ZeroVector); }
    const int32 FirstCell = FMath::FloorToInt(Distance / 1400);
    for (int32 Cell = FirstCell - 3; Cell < FirstCell + 24; ++Cell)
    {
        FRandomStream CellRandom(Cell * 7919 + 5232);
        for (int32 Side : {-1, 1})
        {
            for (int32 J = 0; J < 5; ++J)
            {
                UInstancedStaticMeshComponent* Instances = Scenery[(J == 0 && Scenery.Num() > 1) ? 1 : 0];
                const auto Bounds = Instances->GetStaticMesh()->GetBounds();
                float Size = J == 0 ? CellRandom.FRandRange(800, 2200) : CellRandom.FRandRange(40, 350);
                float Scale = Size / FMath::Max(1.f, Bounds.BoxExtent.GetMax() * 2);
                FVector Location(Cell * 1400.f - Distance + CellRandom.FRandRange(-500, 500),
                    Side * CellRandom.FRandRange(J == 0 ? 1900 : 650, J == 0 ? 4800 : 1600),
                    -(Bounds.Origin.Z - Bounds.BoxExtent.Z) * Scale - Size * .08f);
                FTransform Transform(FRotator(0, CellRandom.FRandRange(-180, 180), 0), Location, FVector(Scale));
                Instances->AddInstance(Transform);
            }
        }
    }
    // Keep instances moving between regeneration boundaries.
}

void ARunnerPawn::UpdateDemon(float Dt)
{
    const float Target = Escaping ? FMath::Min(-620.f+Pursuit*450.f,EscapeEntrance-250.f-Distance) : -620.f+Pursuit*450.f;
    DemonX = Escaping && Distance>EscapeEntrance ? Target : FMath::FInterpTo(DemonX,Target,Dt,3);
    if (JinnVolume)
    {
        const bool HasCreature = Runner::Creature.IsValid();
        JinnVolume->SetRelativeLocation(FVector(DemonX, Lateral * .65f - 130, HasCreature ? 100.f : 200.f));
        JinnVolume->SetRelativeScale3D(HasCreature ? FVector(2.8f, 3.3f, 2.8f) : FVector(2.16f, 2.88f, 4.f));
    }
    if (Runner::Creature.IsValid())
    {
        Runner::Creature->SetActorLocation(GetActorLocation() + FVector(DemonX, Lateral * .65f - 130, Runner::CreatureBaseZ + 3.f * FMath::Sin(DemonPhase * 2.f)));
        const FRotator Facing(0.f, -90.f, 0.f);
        Runner::Creature->SetActorRotation(Facing);
    }
    for (int32 I = 0; I < SmokeCards.Num(); ++I)
    {
        const int32 Group = I % 8;
        const float T = DemonPhase;
        const float Seed = I * 2.399963f;
        FVector P(DemonX, Lateral * .6f, 0);
        float Size = 1.5f;
        if (Group < 4) // trunk: tapering drifting smoke
        {
            float H = (I / 8.f) / 12.f;
            P += FVector(FMath::Sin(Seed + T) * 50, FMath::Cos(Seed + T * .7f) * (20 + H * 35), 80 + H * 270);
            Size = 1.4f + H;
        }
        else if (Group == 4) // recognisable head mass
        {
            P += FVector(FMath::Sin(Seed + T) * 20, FMath::Cos(Seed) * 24, 390 + FMath::Sin(T * 2 + Seed) * 13);
            Size = 1.25f;
        }
        else if (Group < 7) // shoulders and trailing arms
        {
            const float Side = Group == 5 ? -1.f : 1.f;
            P += FVector(FMath::Sin(Seed + T) * 35, Side * (80 + (I / 8.f) * 9), 330 - (I / 8.f) * 13);
            Size = 1.45f;
        }
        else // long wisps trail along the sand
        {
            P += FVector(-I * 3.f, FMath::Sin(Seed + T) * 100, 40 + FMath::Cos(Seed + T) * 22);
            Size = 2.4f;
        }
        UStaticMeshComponent* Card = SmokeCards[I];
        Card->SetRelativeLocation(P);
        const FVector TowardCamera = Camera->GetRelativeLocation() - P;
        Card->SetRelativeRotation(FRotationMatrix::MakeFromZ(TowardCamera).Rotator());
        Card->SetRelativeScale3D(FVector(Size * (1 + .15f * FMath::Sin(Seed + T)), Size, Size));
    }
    for (int32 I = 0; I < Eyes.Num(); ++I)
        Eyes[I]->SetRelativeLocation(FVector(DemonX - (JinnVolume ? 43 : 38), Lateral * .65f - (JinnVolume ? 200 : 0) + (I ? 22 : -22), (JinnVolume ? 330 : 397) + FMath::Sin(DemonPhase * 2) * 5));
}

void ARunnerHUD::Label(const FString& Text, float X, float Y, float Size, FLinearColor Color, bool Center)
{
    UFont* Font = GEngine->GetMediumFont();
    float Width = 0, Height = 0;
    GetTextSize(Text, Width, Height, Font, Size);
    DrawText(Text, FLinearColor(0,0,0,.7f), X - (Center ? Width / 2 : 0) + 2, Y + 2, Font, Size);
    DrawText(Text, Color, X - (Center ? Width / 2 : 0), Y, Font, Size);
}

void ARunnerHUD::DrawHUD()
{
    Super::DrawHUD();
    auto* Runner = Cast<ARunnerPawn>(GetOwningPawn());
    if (!Runner || !Canvas) return;
    const float W = Canvas->SizeX, H = Canvas->SizeY;
    const float S = FMath::Clamp(W / 1600.f, .65f, 1.4f);
    const FLinearColor Sand(1.f, .86f, .58f);
    APlayerController* PC=GetOwningPlayerController();
    if (PC) { PC->bShowMouseCursor=!Runner->Running || Runner->Paused; PC->bEnableClickEvents=true; }
    float MX=-1,MY=-1; if (PC) PC->GetMousePosition(MX,MY);
    auto Inside=[&](float X,float Y,float BW,float BH) { return MX>=X && MX<=X+BW && MY>=Y && MY<=Y+BH; };
    const bool Click=PC && PC->WasInputKeyJustPressed(EKeys::LeftMouseButton);
    if (!Runner->Running && !Runner->Dead && !Runner->Won && !Runner->Paused)
    {
        const FLinearColor Gold(.96f,.7f,.34f);
        for (int32 I=0; I<64; ++I)
        {
            const float T=I/64.f;
            DrawRect(FLinearColor(.025f,.014f,.009f,.88f*FMath::Square(1-T)),W*T*.76f,0,W*.76f/64+1,H);
        }
        DrawRect(FLinearColor(.02f,.012f,.008f,.45f),0,0,W,26*S);
        DrawRect(FLinearColor(.02f,.012f,.008f,.55f),0,H-68*S,W,68*S);
        const float X=W*.075f;
        const float StarY=H*.16f;
        for (int32 I=0; I<16; ++I)
        {
            const float A=I*PI/8, B=(I+1)*PI/8;
            const float R1=(I%2 ? 12.f : 25.f)*S,R2=((I+1)%2 ? 12.f : 25.f)*S;
            DrawLine(X+R1*FMath::Cos(A),StarY+R1*FMath::Sin(A),X+R2*FMath::Cos(B),StarY+R2*FMath::Sin(B),Gold,1.4f*S);
        }
        DrawLine(X+43*S,StarY,X+360*S,StarY,FLinearColor(.7f,.43f,.17f),S);
        Label(TEXT("A DESERT FANTASY CHASE"),X,H*.215f,.85f*S,Gold);
        Label(TEXT("ARABIAN"),X-4*S,H*.265f,4.7f*S,Sand);
        Label(TEXT("RUNNER"),X-4*S,H*.36f,4.7f*S,Gold);
        Label(TEXT("The sands remember. The jinn follows."),X,H*.49f,1.05f*S,Sand);
        const float BY=H*.59f,BW=340*S,BH=62*S; const bool Hover=Inside(X,BY,BW,BH);
        DrawRect(Hover ? FLinearColor(.31f,.14f,.055f,.95f) : FLinearColor(.13f,.055f,.025f,.92f),X,BY,BW,BH);
        DrawLine(X,BY,X+BW,BY,Gold,2*S); DrawLine(X,BY+BH,X+BW,BY+BH,Gold,S);
        DrawLine(X,BY,X,BY+BH,Gold,S); DrawLine(X+BW,BY,X+BW,BY+BH,Gold,S);
        Label(TEXT("START JOURNEY"),X+BW*.5f,BY+18*S,1.35f*S,Sand,true);
        Label(TEXT("PRESS ENTER"),X,H*.71f,.8f*S,Gold);
        Label(TEXT("200 coins. One escape."),X,H*.78f,1.05f*S,Sand);
        Label(FString::Printf(TEXT("BEST %d"),Runner->Best),W-200*S,47*S,.9f*S,Sand);
        Label(TEXT("A / D  MOVE     SPACE  JUMP     S / CTRL  SLIDE"),X,H-44*S,.8f*S,Sand);
        if (Click && Hover) Runner->StartOrRestart();
        return;
    }
    if (Runner->Won || Runner->Paused || Runner->Dead)
    {
        const float X=W-190*S,Y=H-60*S;
        DrawRect(FLinearColor(.06f,.03f,.015f,.9f),X,Y,160*S,38*S);
        Label(TEXT("H  HOME"),X+80*S,Y+10*S,.9f*S,Sand,true);
        if (Click && Inside(X,Y,160*S,38*S)) { Runner->GoHome(); return; }
    }

    if (Runner->HitFlash > 0) DrawRect(FLinearColor(.6f, 0, 0, Runner->HitFlash * .3f), 0, 0, W, H);
    if (Runner->Won)
    {
        DrawRect(FLinearColor(.018f,.012f,.006f,.88f),0,0,W,H);
        const FLinearColor VictoryGold(1.f,.75f,.3f);
        DrawLine(W*.28f,H*.27f,W*.72f,H*.27f,VictoryGold,2*S);
        Label(TEXT("YOU WON"),W/2,H*.32f,4.f*S,VictoryGold,true);
        Label(TEXT("SAFE INSIDE THE TUNNEL - YOU ESCAPED THE JINN"),W/2,H*.46f,1.15f*S,Sand,true);
        Label(FString::Printf(TEXT("%dm    SCORE %d    BEST %d"),FMath::FloorToInt(Runner->Distance/100),Runner->Score,Runner->Best),W/2,H*.55f,1.2f*S,FLinearColor::White,true);
        DrawLine(W*.28f,H*.63f,W*.72f,H*.63f,VictoryGold,2*S);
        Label(TEXT("ENTER TO PLAY AGAIN"),W/2,H*.71f,1.4f*S,VictoryGold,true);
        return;
    }
    if (!Runner->Running || Runner->Paused)
    {
        DrawRect(FLinearColor(.025f, .018f, .012f, .78f), 0, 0, W, H);
        Label(Runner->Dead ? Runner->Prompt : Runner->Paused ? TEXT("PAUSED") : TEXT("ARABIAN RUNNER"),
              W/2, H * .23f, 2.8f*S, Sand, true);
        FString Line = Runner->Dead ? FString::Printf(TEXT("Score %d    Best %d"), Runner->Score, Runner->Best) :
            TEXT("Through the dunes. Beyond the shadow.");
        Label(Line, W/2, H * .35f, 1.3f*S, FLinearColor::White, true);
        Label(Runner->Paused ? TEXT("ENTER to resume") : TEXT("ENTER TO PLAY"), W/2, H*.48f, 1.5f*S, Sand, true);
        Label(TEXT("AUTO RUN     A / D   MOVE     SPACE   JUMP     S / CTRL   SLIDE"),
              W/2, H*.61f, .95f*S, FLinearColor::White, true);
        Label(TEXT("Collect 200 coins to escape. Keep collecting 20 coins per 400m or the jinn catches you."),
              W/2, H*.68f, .9f*S, Sand, true);
        if (!Runner->ArtReady)
            Label(TEXT("DEVELOPMENT BUILD - MetaHuman and animations are not assembled"),
                  W/2, H*.83f, .85f*S, FLinearColor(1,.6f,.35f), true);
        return;
    }
    const int32 Checkpoint = FMath::FloorToInt(Runner->Distance / 40000.f) + 1;
    const int32 Required = Checkpoint * 20;
    const int32 Remaining = FMath::Max(0, FMath::CeilToInt((Checkpoint * 40000.f - Runner->Distance) / 100.f));
    const bool Secured = Runner->Coins >= Required;
    const FLinearColor Gold(.95f,.64f,.20f,1);
    const FLinearColor Warning = Secured ? FLinearColor(.55f,.85f,.61f,1) : Remaining < 100 ? FLinearColor(1,.28f,.13f,1) : Gold;
    DrawRect(FLinearColor(.025f,.018f,.012f,.88f), 24*S, 22*S, 302*S, 142*S);
    DrawRect(Warning, 24*S, 22*S, 4*S, 142*S);
    for (int32 I=0; I<24; ++I)
    {
        const float A=I*2*PI/24, B=(I+1)*2*PI/24;
        DrawLine((57+13*FMath::Cos(A))*S,(55+13*FMath::Sin(A))*S,(57+13*FMath::Cos(B))*S,(55+13*FMath::Sin(B))*S,Gold,2*S);
    }
    Label(Runner->Escaping ? TEXT("ESCAPE TUNNEL") : TEXT("COINS - ESCAPE AT 200"), 82*S, 34*S, .9f*S, Gold);
    Label(FString::Printf(TEXT("%d / 200"), Runner->Coins), 82*S, 53*S, 1.8f*S, FLinearColor::White);
    Label(Runner->Escaping ? FString::Printf(TEXT("%dm TO FREEDOM"), FMath::Max(0,FMath::CeilToInt((Runner->EscapeExit-Runner->Distance)/100))) : Secured ? TEXT("TRIBUTE SECURED") : FString::Printf(TEXT("%d MORE COINS NEEDED"), Required-Runner->Coins), 42*S, 98*S, .85f*S, Warning);
    DrawRect(FLinearColor(.18f,.14f,.09f,1),42*S,123*S,264*S,5*S);
    DrawRect(Warning,42*S,123*S,264*S*FMath::Clamp(float(Runner->Coins)/Runner::WinCoins,0.f,1.f),5*S);
    Label(Runner->Escaping ? TEXT("THE JINN CANNOT PASS THE GATE") : FString::Printf(TEXT("CHECKPOINT %dm  /  %dm LEFT"),Checkpoint*400,Remaining),42*S,136*S,.75f*S,FLinearColor::White);
    Label(FString::Printf(TEXT("%dm     SCORE %d"),FMath::FloorToInt(Runner->Distance/100),Runner->Score),28*S,177*S,.95f*S,Sand);
    DrawRect(FLinearColor(0,0,0,.5f), W-250*S, 35*S, 205*S, 10*S);
    DrawRect(FLinearColor(.75f,.12f,.05f), W-250*S, 35*S, 205*S*Runner->Pursuit, 10*S);
    Label(TEXT("THE JINN"), W-250*S, 53*S, .8f*S, Sand);
    DrawRect(FLinearColor(.025f,.018f,.012f,.8f), W-260*S, 76*S, 220*S, 70*S);
    Label(TEXT("BONES"), W-246*S, 82*S, .8f*S, Sand);
    // Three femur silhouettes; spent health remains as dark cracked bones.
    for (int32 I=0; I<3; ++I)
    {
        const float X=W-(227-I*66)*S, Y=119*S;
        const FLinearColor C=I<Runner->Health ? FLinearColor(1,.89f,.68f) : FLinearColor(.25f,.20f,.16f);
        DrawLine(X-15*S,Y,X+15*S,Y,C,7*S);
        for (int32 End : {-1,1}) for (int32 Lobe : {-1,1})
            for (int32 Seg=0; Seg<12; ++Seg)
            {
                const float A=Seg*2*PI/12, B=(Seg+1)*2*PI/12;
                const float CX=X+End*17*S, CY=Y+Lobe*4*S;
                DrawLine(CX+5*S*FMath::Cos(A),CY+5*S*FMath::Sin(A),CX+5*S*FMath::Cos(B),CY+5*S*FMath::Sin(B),C,4*S);
            }
        if (I>=Runner->Health) DrawLine(X-4*S,Y-9*S,X+4*S,Y+9*S,FLinearColor(.8f,.23f,.12f),2*S);
    }
    Label(TEXT("ENTER  resume    P  pause"), W-145*S, H-40*S, .8f*S, FLinearColor::White);
}

#if WITH_EDITOR
// Editor-only functional testing invokes exactly the same actions as the keys.
static FAutoConsoleCommandWithWorldAndArgs RunnerQAAction(
    TEXT("ar.qa.Action"), TEXT("Editor functional test input: start, left, right, jump, slide, pause"),
    FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
    {
        if (!World || Args.IsEmpty()) return;
        auto* Pawn = Cast<ARunnerPawn>(UGameplayStatics::GetPlayerPawn(World, 0));
        if (!Pawn) return;
        const FString Action = Args[0].ToLower();
        if (Action == TEXT("probe"))
        {
            FString Contacts;
            auto Check = [&](float FromX, float ToX, float Y, float Z)
            {
                FHitResult Contact;
                FCollisionQueryParams Query(SCENE_QUERY_STAT(RunnerQAProbe), true, Pawn);
                const bool Blocked = World->SweepSingleByChannel(Contact, FVector(FromX, Y, Z), FVector(ToX, Y, Z), FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(42.f, 92.f), Query);
                if (Blocked)
                {
                    const auto* Mesh = Cast<UStaticMeshComponent>(Contact.GetComponent());
                    Contacts += FString::Printf(TEXT("%s:%s|"), Contact.GetActor() ? *Contact.GetActor()->GetName() : TEXT("none"), Mesh && Mesh->GetStaticMesh() ? *Mesh->GetStaticMesh()->GetName() : TEXT("unknown"));
                }
                return Blocked;
            };
            const bool ArchClear = !Check(4700, 5700, 0, 100);
            bool BrickBlocks = false;
            TArray<AActor*> Architecture;
            UGameplayStatics::GetAllActorsOfClass(World, AActor::StaticClass(), Architecture);
            for (AActor* Actor : Architecture)
            {
                if (FMath::Abs(Actor->GetActorLocation().X - 5200.f) > 10.f) continue;
                TArray<UStaticMeshComponent*> Meshes;
                Actor->GetComponents<UStaticMeshComponent>(Meshes);
                for (auto* Component : Meshes)
                    if (Component->GetStaticMesh() && Component->GetStaticMesh()->GetName() == TEXT("SM_WeatheredGateway"))
                    {
                        FHitResult BrickContact;
                        FCollisionQueryParams BrickQuery(SCENE_QUERY_STAT(RunnerArchBrickTest), true);
                        BrickBlocks = Component->LineTraceComponent(BrickContact, FVector(4700, 765, 100), FVector(5700, 765, 100), BrickQuery);
                    }
            }
            const bool MawLeft = !Check(17200, 20800, -260, 100);
            const bool MawCenter = !Check(17200, 20800, 0, 100);
            const bool MawRight = !Check(17200, 20800, 260, 100);
            const FString Report = FString::Printf(TEXT("{\"arch_opening_clear\":%s,\"arch_bricks_block\":%s,\"maw_lanes_clear\":[%s,%s,%s]}"), ArchClear ? TEXT("true") : TEXT("false"), BrickBlocks ? TEXT("true") : TEXT("false"), MawLeft ? TEXT("true") : TEXT("false"), MawCenter ? TEXT("true") : TEXT("false"), MawRight ? TEXT("true") : TEXT("false"));
            FFileHelper::SaveStringToFile(Report, *(FPaths::ProjectSavedDir() / TEXT("SolidCollisionValidation.json")));
            FFileHelper::SaveStringToFile(Contacts, *(FPaths::ProjectSavedDir() / TEXT("SolidCollisionContacts.txt")));
        }
        else if (Action == TEXT("start")) Pawn->StartOrRestart();
        else if (Action == TEXT("run")) Pawn->RunPressed();
        else if (Action == TEXT("release")) Pawn->RunReleased();

        else if (Action == TEXT("left")) Pawn->Left();
        else if (Action == TEXT("right")) Pawn->Right();
        else if (Action == TEXT("jump")) Pawn->JumpAction();
        else if (Action == TEXT("slide")) Pawn->SlideAction();
        else if (Action == TEXT("pause")) Pawn->TogglePause();
        else if (Action == TEXT("home")) Pawn->GoHome();
    }));
#endif
