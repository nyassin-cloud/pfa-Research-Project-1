using UnrealBuildTool;
public class ArabianRunnerEditorTarget : TargetRules
{
    public ArabianRunnerEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.V7;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("ArabianRunner");
    }
}
