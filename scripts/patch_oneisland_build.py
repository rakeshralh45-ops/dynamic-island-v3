from pathlib import Path

root = Path("extracted/OneIslandLauncher")

def replace_once(relative_path, old, new):
    path = root / relative_path
    source = path.read_text()
    if old not in source:
        raise SystemExit(f"Patch anchor not found: {relative_path}: {old[:80]!r}")
    path.write_text(source.replace(old, new, 1))

replace_once(
    "feature-quick-panel/src/main/java/com/oneisland/feature/quickpanel/ControlPanelScreen.kt",
    "import androidx.compose.ui.semantics.mergeDescendants\n",
    ""
)
replace_once(
    "feature-quick-panel/src/main/java/com/oneisland/feature/quickpanel/QuickPanelOverlayService.kt",
    "class QuickPanelHostActivity : ComponentActivity() {\n    private var modeState",
    "class QuickPanelHostActivity : ComponentActivity() {\n    private lateinit var settingsStore: QuickPanelSettingsStore\n    private var modeState"
)
overlay = root / "feature-island/src/main/java/com/jerry/dynamicisland/OverlayService.kt"
source = overlay.read_text()
if "import androidx.compose.foundation.layout.offset\n" not in source:
    anchor = "import androidx.compose.foundation.layout.padding\n"
    if anchor not in source:
        raise SystemExit("OverlayService import anchor not found")
    source = source.replace(anchor, anchor + "import androidx.compose.foundation.layout.offset\n", 1)
anchor = """private fun CompactPureBlackPill(
    prefs: IslandPillPreferences,
    uiState: DynamicPillUiState,
    context: Context,
    onPillDrag: (Float, Float) -> Unit,
    onPillDragEnd: () -> Unit
) {
    val minW"""
replacement = """private fun CompactPureBlackPill(
    prefs: IslandPillPreferences,
    uiState: DynamicPillUiState,
    context: Context,
    onPillDrag: (Float, Float) -> Unit,
    onPillDragEnd: () -> Unit
) {
    val indicatorColor = uiState.activeLightColorArgb?.let { Color(it) } ?: OneIslandColors.ActiveBlue
    val minW"""
if anchor not in source:
    raise SystemExit("CompactPureBlackPill anchor not found")
overlay.write_text(source.replace(anchor, replacement, 1))
print("Applied source-level Kotlin fixes.")
