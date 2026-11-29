from pathlib import Path

root = Path("extracted/OneIslandLauncher")

def replace(path, old, new):
    p = root / path
    s = p.read_text()
    if old not in s:
        raise SystemExit(f"Expected source text not found in {path}")
    p.write_text(s.replace(old, new, 1))

replace(
    "feature-quick-panel/src/main/java/com/oneisland/feature/quickpanel/ControlPanelScreen.kt",
    "import androidx.compose.ui.semantics.mergeDescendants\n",
    ""
)
replace(
    "feature-quick-panel/src/main/java/com/oneisland/feature/quickpanel/QuickPanelOverlayService.kt",
    "class QuickPanelHostActivity : ComponentActivity() {\n    private var modeState",
    "class QuickPanelHostActivity : ComponentActivity() {\n    private lateinit var settingsStore: QuickPanelSettingsStore\n    private var modeState"
)
replace(
    "feature-island/src/main/java/com/jerry/dynamicisland/OverlayService.kt",
    "import androidx.compose.foundation.layout.padding\n",
    "import androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.layout.offset\n"
)
replace(
    "feature-island/src/main/java/com/jerry/dynamicisland/OverlayService.kt",
    "private fun CompactPureBlackPill(\n    prefs: IslandPillPreferences,\n    uiState: DynamicPillUiState,\n    context: Context,\n    onPillDrag: (Float, Float) -> Unit,\n    onPillDragEnd: () -> Unit\n) {\n    val minW",
    "private fun CompactPureBlackPill(\n    prefs: IslandPillPreferences,\n    uiState: DynamicPillUiState,\n    context: Context,\n    onPillDrag: (Float, Float) -> Unit,\n    onPillDragEnd: () -> Unit\n) {\n    val indicatorColor = uiState.activeLightColorArgb?.let { Color(it) } ?: OneIslandColors.ActiveBlue\n    val minW"
)

print("Applied OneIsland Kotlin compile fixes.")
