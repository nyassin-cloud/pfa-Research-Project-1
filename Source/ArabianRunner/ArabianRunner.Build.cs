using UnrealBuildTool;
public class ArabianRunner : ModuleRules
{
    public ArabianRunner(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new [] { "Core", "CoreUObject", "Engine", "InputCore", "Niagara" });
    }
}
