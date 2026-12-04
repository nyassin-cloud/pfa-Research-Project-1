#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "GameFramework/SaveGame.h"
#include "Engine/DataAsset.h"
#include "RunnerGame.generated.h"

class UCameraComponent;
class UPointLightComponent;
class USkeletalMeshComponent;
class UStaticMeshComponent;
class UInstancedStaticMeshComponent;
class UMaterialInterface;
class UAnimSequence;
class USkeletalMesh;
class UStaticMesh;

/** Production art is assigned here; runtime never substitutes a mannequin. */
UCLASS(BlueprintType)
class ARABIANRUNNER_API URunnerArt : public UDataAsset
{
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere, BlueprintReadWrite) TSoftClassPtr<AActor> MetaHuman;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) TSoftObjectPtr<USkeletalMesh> Explorer;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) TSoftObjectPtr<UAnimSequence> Run;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) TSoftObjectPtr<UAnimSequence> Jump;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) TSoftObjectPtr<UAnimSequence> Slide;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) TSoftObjectPtr<UMaterialInterface> Smoke;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) TSoftObjectPtr<UMaterialInterface> SmokeVolume;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) TSoftObjectPtr<UMaterialInterface> EyeGlow;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) TSoftObjectPtr<UStaticMesh> Ground;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) TSoftObjectPtr<UStaticMesh> Rock;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) TSoftObjectPtr<UStaticMesh> Ledge;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) TSoftObjectPtr<UMaterialInterface> Stone;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) TSoftObjectPtr<UMaterialInterface> Warning;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) TSoftObjectPtr<UMaterialInterface> Gold;
};

UCLASS()
class ARABIANRUNNER_API URunnerSave : public USaveGame
{
    GENERATED_BODY()
public:
    UPROPERTY() int32 BestScore = 0;
};

struct FRunnerHazard
{
    int32 Kind = 0; // 0: jump, 1: slide, 2: dart, 3: coin.
    int32 Lane = 0;
    float X = 0;
    float AnchorX = 0;
    float Age = 0;
    float WarningTime = 0;
    bool Resolved = false;
    TWeakObjectPtr<UStaticMeshComponent> Visual;
    TArray<TWeakObjectPtr<UStaticMeshComponent>> Supports;
};

UCLASS()
class ARABIANRUNNER_API ARunnerPawn : public APawn
{
    GENERATED_BODY()
public:
    ARunnerPawn();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void SetupPlayerInputComponent(UInputComponent* Input) override;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Art") TObjectPtr<URunnerArt> Art;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UCameraComponent> Camera;
    UPROPERTY(VisibleAnywhere) TObjectPtr<USkeletalMeshComponent> Explorer;
    UPROPERTY(BlueprintReadOnly) float Distance = 0;
    UPROPERTY(BlueprintReadOnly) float Speed = 1800;
    UPROPERTY(BlueprintReadOnly) float Pursuit = 0.22f;
    UPROPERTY(BlueprintReadOnly) int32 Coins = 0;
    UPROPERTY(BlueprintReadOnly) int32 Score = 0;
    UPROPERTY(BlueprintReadOnly) int32 Best = 0;
    UPROPERTY(BlueprintReadOnly) bool Running = false;
    UPROPERTY(BlueprintReadOnly) bool Dead = false;
    UPROPERTY(BlueprintReadOnly) bool Won = false;
    UPROPERTY(BlueprintReadOnly) bool Escaping = false;
    UPROPERTY(BlueprintReadOnly) float EscapeEntrance = 0;
    UPROPERTY(BlueprintReadOnly) float EscapeExit = 0;
    UPROPERTY(BlueprintReadOnly) bool Paused = false;
    UPROPERTY(BlueprintReadOnly) bool ArtReady = false;
    UPROPERTY(BlueprintReadOnly) FString Prompt;
    UPROPERTY(BlueprintReadOnly) float HitFlash = 0;
    UPROPERTY(BlueprintReadOnly) bool RunHeld = false;
    UPROPERTY(BlueprintReadOnly) int32 Health = 3;
    void RunPressed();
    void RunReleased();
    void StartOrRestart();
    void GoHome();
    void TogglePause();
    void Left();
    void Right();
    void JumpAction();
    void SlideAction();
    int32 GetWarningLane() const;
    FString GetTrapCue() const;
private:
    UPROPERTY() TObjectPtr<UStaticMeshComponent> JinnVolume;
    UPROPERTY() TObjectPtr<AActor> ExplorerActor;
    UPROPERTY() TObjectPtr<USkeletalMeshComponent> AnimationMesh;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> SmokeCards;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Eyes;
    UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Scenery;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Floors;
    TArray<FRunnerHazard> Hazards;
    FRandomStream Random;
    int32 Lane = 0;
    int32 LastBlockedLane = 2;
    float Lateral = 0;
    float Height = 0;
    float VerticalSpeed = 0;
    float SlideTime = 0;
    float Invulnerability = 0;
    float Elapsed = 0;
    float NextRow = 0;
    float SceneryOrigin = -100000;
    float DemonPhase = 0;
    float DemonX = -430;
    UPROPERTY() TObjectPtr<UStaticMesh> Plane;
    UPROPERTY() TObjectPtr<UStaticMesh> Sphere;
    UStaticMeshComponent* AddMesh(UStaticMesh* Mesh, const FVector& Position, const FVector& Scale, UMaterialInterface* Material = nullptr);
    void SpawnRow();
    void UpdateHazards(float Dt, float Advance);
    void UpdateScenery();
    void UpdateDemon(float Dt);
    void Hit();
    void EndRun();
    void BeginEscape();
    void WinRun();
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> EscapeMeshes;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> EscapeGate;
    UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> EscapeLights;
    TArray<FVector> EscapeGateBases;
    void PlayPose(UAnimSequence* Animation, bool Loop);
    void ReadBest();
};

UCLASS()
class ARABIANRUNNER_API ARunnerHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
private:
    void Label(const FString& Text, float X, float Y, float Size, FLinearColor Color, bool Center = false);
};

UCLASS()
class ARABIANRUNNER_API ARunnerGameMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ARunnerGameMode();
};
