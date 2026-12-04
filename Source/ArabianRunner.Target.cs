using UnrealBuildTool;
public class ArabianRunnerTarget : TargetRules
{
    public ArabianRunnerTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.V7;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("ArabianRunner");
    }
}
