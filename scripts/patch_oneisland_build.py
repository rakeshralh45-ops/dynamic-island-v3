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

activity = root / "feature-launcher/src/main/java/com/oneisland/feature/launcher/OneIslandLauncherActivity.kt"
replace_once(
    "feature-launcher/src/main/java/com/oneisland/feature/launcher/OneIslandLauncherActivity.kt",
    """                    containerColor = when (settings.dockStyle) {""",
    """                    contentPadding = PaddingValues(horizontal = 10.dp, vertical = 9.dp),
                    containerColor = when (settings.dockStyle) {"""
)
s = activity.read_text()
s = s.replace("decodeLauncherWallpaper(context, uri)", "decodeLauncherWallpaper(context, Uri.parse(uri))")
s = s.replace(
    "page == (PAGE_CENTER_HOME + settings.homePageCount) -> AllAppsGridPage(",
    "(PAGE_CENTER_HOME + settings.homePageCount) -> AllAppsGridPage("
)
s = s.replace(
    """                        if (storage != null) {
                            val (total, used, free) = storage
""",
    """                        val storageSnapshot = storage
                        if (storageSnapshot != null) {
                            val (total, used, free) = storageSnapshot
"""
)

helpers = r'''
@Composable
private fun AllAppsGridPage(
    allApps: List<InstalledAppEntry>,
    appsCache: InstalledAppsCache,
    pinnedPackages: Set<String>,
    gridColumns: Int,
    iconSizeDp: Int,
    onTogglePin: (String) -> Unit
) {
    val context = LocalContext.current
    LazyVerticalGrid(
        columns = GridCells.Fixed(gridColumns.coerceIn(3, 6)),
        contentPadding = PaddingValues(horizontal = 18.dp, vertical = 12.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp),
        horizontalArrangement = Arrangement.spacedBy(10.dp),
        modifier = Modifier.fillMaxSize()
    ) {
        items(items = allApps, key = { it.componentKey }) { app ->
            LauncherAppTile(
                app = app,
                appsCache = appsCache,
                isPinned = app.packageName in pinnedPackages,
                iconSizeDp = iconSizeDp,
                onClick = { appsCache.launchApp(context, app) },
                onLongClick = { onTogglePin(app.packageName) }
            )
        }
    }
}

@Composable
private fun FolderOverlaySheet(
    folder: LauncherFolder,
    allApps: List<InstalledAppEntry>,
    appsCache: InstalledAppsCache,
    editingApps: Boolean,
    onToggleEditApps: () -> Unit,
    onToggleAppMembership: (String) -> Unit,
    onRenameFolder: (String) -> Unit,
    onDeleteFolder: () -> Unit,
    onMoveFolder: (Int) -> Unit,
    onMoveApp: (String, Int) -> Unit,
    onRemoveAppFromFolder: (String) -> Unit,
    onClose: () -> Unit
) {
    val context = LocalContext.current
    val folderApps = remember(allApps, folder.packageNames) {
        allApps.filter { it.packageName in folder.packageNames }
    }
    var showRename by remember(folder.id) { mutableStateOf(false) }
    var renameDraft by remember(folder.id, folder.name) { mutableStateOf(folder.name) }

    Box(
        modifier = Modifier.fillMaxSize().background(Color.Black.copy(alpha = 0.72f))
            .clickable(onClick = onClose).padding(24.dp),
        contentAlignment = Alignment.Center
    ) {
        FrostedGlassCard(
            modifier = Modifier.fillMaxWidth().clickable(enabled = false) {},
            contentPadding = PaddingValues(20.dp)
        ) {
            Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    Text(folder.name, color = OneIslandColors.TextPrimary, fontSize = 20.sp, fontWeight = FontWeight.Bold)
                    Row(horizontalArrangement = Arrangement.spacedBy(4.dp), verticalAlignment = Alignment.CenterVertically) {
                        TextButton(onClick = { onMoveFolder(-1) }) { Text("↑") }
                        TextButton(onClick = { onMoveFolder(1) }) { Text("↓") }
                        TextButton(onClick = { renameDraft = folder.name; showRename = true }) { Text("Rename") }
                        TextButton(onClick = onDeleteFolder) { Text("Delete") }
                        TextButton(onClick = onToggleEditApps) { Text(if (editingApps) "Done" else "Edit") }
                        TextButton(onClick = onClose) { Text("Close") }
                    }
                }
                val listToShow = if (editingApps) allApps else folderApps
                if (listToShow.isEmpty()) {
                    Text("No apps in this folder yet. Tap Edit to add apps.", color = OneIslandColors.TextSecondary, fontSize = 13.sp)
                } else {
                    LazyVerticalGrid(
                        columns = GridCells.Fixed(4),
                        verticalArrangement = Arrangement.spacedBy(14.dp),
                        horizontalArrangement = Arrangement.spacedBy(10.dp),
                        modifier = Modifier.fillMaxWidth().height(260.dp)
                    ) {
                        items(items = listToShow, key = { it.componentKey }) { app ->
                            val selected = app.packageName in folder.packageNames
                            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                                LauncherAppTile(
                                    app = app,
                                    appsCache = appsCache,
                                    isPinned = editingApps && selected,
                                    onClick = {
                                        if (editingApps) onToggleAppMembership(app.packageName)
                                        else { onClose(); appsCache.launchApp(context, app) }
                                    },
                                    onLongClick = {
                                        if (editingApps) onToggleAppMembership(app.packageName)
                                        else onRemoveAppFromFolder(app.packageName)
                                    }
                                )
                                if (!editingApps) {
                                    Row {
                                        TextButton(onClick = { onMoveApp(app.packageName, -1) }) { Text("↑") }
                                        TextButton(onClick = { onMoveApp(app.packageName, 1) }) { Text("↓") }
                                        TextButton(onClick = { onRemoveAppFromFolder(app.packageName) }) { Text("Remove") }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    if (showRename) {
        AlertDialog(
            onDismissRequest = { showRename = false },
            title = { Text("Rename folder") },
            text = {
                OutlinedTextField(value = renameDraft, onValueChange = { renameDraft = it }, singleLine = true, label = { Text("Folder name") })
            },
            confirmButton = {
                TextButton(onClick = {
                    if (renameDraft.isNotBlank()) onRenameFolder(renameDraft.trim())
                    showRename = false
                }) { Text("Save") }
            },
            dismissButton = { TextButton(onClick = { showRename = false }) { Text("Cancel") } }
        )
    }
}

@Composable
private fun AppSearchDrawerSheet(
    allApps: List<InstalledAppEntry>,
    appsCache: InstalledAppsCache,
    query: String,
    onQueryChange: (String) -> Unit,
    pinnedPackages: Set<String>,
    onTogglePin: (String) -> Unit,
    onClose: () -> Unit
) {
    val context = LocalContext.current
    val filtered = remember(allApps, query) {
        val q = query.trim().lowercase(Locale.getDefault())
        if (q.isEmpty()) allApps else allApps.filter { it.label.lowercase(Locale.getDefault()).contains(q) }
    }
    OneIslandObsidianBackground(overlayAlpha = 0.96f) {
        Column(
            modifier = Modifier.fillMaxSize().navigationBarsPadding().padding(horizontal = 18.dp, vertical = 14.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            OneIslandMinimalStatusBar()
            Row(modifier = Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                OutlinedTextField(
                    value = query,
                    onValueChange = onQueryChange,
                    placeholder = { Text("Search installed apps...", color = OneIslandColors.TextMuted, fontSize = 14.sp) },
                    leadingIcon = { Icon(Icons.Rounded.Search, contentDescription = "Search", tint = OneIslandColors.TextSecondary) },
                    trailingIcon = {
                        if (query.isNotEmpty()) Icon(Icons.Rounded.Close, contentDescription = "Clear", tint = OneIslandColors.TextSecondary, modifier = Modifier.clickable { onQueryChange("") })
                    },
                    singleLine = true,
                    shape = RoundedCornerShape(22.dp),
                    colors = OutlinedTextFieldDefaults.colors(
                        focusedTextColor = OneIslandColors.TextPrimary,
                        unfocusedTextColor = OneIslandColors.TextPrimary,
                        focusedBorderColor = OneIslandColors.ActiveBlue,
                        unfocusedBorderColor = Color.White.copy(alpha = 0.16f),
                        focusedContainerColor = OneIslandColors.GlassCardFill,
                        unfocusedContainerColor = OneIslandColors.GlassCardFill
                    ),
                    modifier = Modifier.weight(1f)
                )
                Box(
                    modifier = Modifier.size(44.dp).clip(CircleShape).background(OneIslandColors.TileInactive)
                        .border(BorderStroke(1.dp, OneIslandColors.GlassRimBrush), CircleShape).clickable(onClick = onClose),
                    contentAlignment = Alignment.Center
                ) { Icon(Icons.Rounded.Close, contentDescription = "Close Search", tint = OneIslandColors.TextPrimary, modifier = Modifier.size(20.dp)) }
            }
            LazyVerticalGrid(
                columns = GridCells.Fixed(4),
                contentPadding = PaddingValues(vertical = 8.dp),
                verticalArrangement = Arrangement.spacedBy(16.dp),
                horizontalArrangement = Arrangement.spacedBy(10.dp),
                modifier = Modifier.weight(1f).fillMaxWidth()
            ) {
                items(items = filtered, key = { it.componentKey }) { app ->
                    LauncherAppTile(
                        app = app,
                        appsCache = appsCache,
                        isPinned = app.packageName in pinnedPackages,
                        onClick = { onClose(); appsCache.launchApp(context, app) },
                        onLongClick = { onTogglePin(app.packageName) }
                    )
                }
            }
        }
    }
}

@OptIn(ExperimentalFoundationApi::class)
@Composable
private fun LauncherAppTile(
    app: InstalledAppEntry,
    appsCache: InstalledAppsCache,
    isPinned: Boolean = false,
    iconSizeDp: Int = 54,
    onClick: () -> Unit,
    onLongClick: () -> Unit,
    onPositioned: (Rect) -> Unit = {},
    onDragStart: (Offset) -> Unit = {},
    onDrag: (Offset) -> Unit = {},
    onDragEnd: () -> Unit = {},
    onDragCancel: () -> Unit = onDragEnd
) {
    var rootBounds by remember(app.packageName) { mutableStateOf<Rect?>(null) }
    val iconBmp = appsCache.getCachedIcon(app.packageName)
    Column(
        modifier = Modifier.fillMaxWidth()
            .onGloballyPositioned { coordinates ->
                val bounds = coordinates.boundsInRoot()
                rootBounds = bounds
                onPositioned(bounds)
            }
            .pointerInput(app.packageName) {
                detectDragGesturesAfterLongPress(
                    onDragStart = { local ->
                        val bounds = rootBounds
                        onDragStart(if (bounds == null) local else Offset(bounds.left + local.x, bounds.top + local.y))
                    },
                    onDrag = { change, _ ->
                        change.consume()
                        val bounds = rootBounds
                        onDrag(if (bounds == null) change.position else Offset(bounds.left + change.position.x, bounds.top + change.position.y))
                    },
                    onDragEnd = onDragEnd,
                    onDragCancel = onDragCancel
                )
            }
            .combinedClickable(onClick = onClick, onLongClick = onLongClick),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Box {
            SquircleAppIcon(bitmap = iconBmp, label = app.label, iconSize = iconSizeDp.coerceIn(32, 88).dp)
            if (isPinned) {
                Box(
                    modifier = Modifier.align(Alignment.TopEnd).size(14.dp).clip(CircleShape).background(OneIslandColors.ActiveBlue),
                    contentAlignment = Alignment.Center
                ) { Icon(Icons.Rounded.Check, contentDescription = "Pinned", tint = Color.White, modifier = Modifier.size(10.dp)) }
            }
        }
        Spacer(modifier = Modifier.height(6.dp))
        Text(
            text = app.label,
            color = OneIslandColors.TextPrimary,
            fontSize = 11.sp,
            fontWeight = FontWeight.Medium,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis,
            textAlign = TextAlign.Center
        )
    }
}

@Composable
private fun DockSquircleItem(
    icon: ImageVector,
    label: String,
    iconSizeDp: Int = 25,
    plateColor: Color,
    iconTint: Color,
    onClick: () -> Unit
) {
    // Uniform glass plates and bounded dimensions keep all five shortcuts
    // balanced and prevent edge clipping on compact screens.
    val plateSize = (iconSizeDp + 10).coerceIn(46, 58)
    val glyphSize = (iconSizeDp * 0.62f).toInt().coerceIn(22, 28)
    SquircleIconPlate(
        icon = icon,
        contentDescription = label,
        plateSize = plateSize.dp,
        iconSize = glyphSize.dp,
        plateColor = Color.White.copy(alpha = 0.075f),
        iconTint = Color.White.copy(alpha = 0.96f),
        showRim = true,
        onClick = onClick
    )
}

@OptIn(ExperimentalFoundationApi::class)
@Composable
private fun DockAppTile(
    app: InstalledAppEntry,
    appsCache: InstalledAppsCache,
    onClick: () -> Unit,
    iconSizeDp: Int,
    showLabel: Boolean,
    onDragEnd: (Offset) -> Unit
) {
    var rootBounds by remember(app.packageName) { mutableStateOf<Rect?>(null) }
    var dragPosition by remember(app.packageName) { mutableStateOf(Offset.Zero) }
    Column(
        modifier = Modifier.onGloballyPositioned { rootBounds = it.boundsInRoot() }
            .pointerInput(app.packageName) {
                detectDragGesturesAfterLongPress(
                    onDragStart = { local ->
                        val bounds = rootBounds
                        dragPosition = if (bounds == null) local else Offset(bounds.left + local.x, bounds.top + local.y)
                    },
                    onDrag = { change, _ ->
                        change.consume()
                        val bounds = rootBounds
                        dragPosition = if (bounds == null) change.position else Offset(bounds.left + change.position.x, bounds.top + change.position.y)
                    },
                    onDragEnd = { onDragEnd(dragPosition) },
                    onDragCancel = { onDragEnd(dragPosition) }
                )
            }
            .combinedClickable(onClick = onClick, onLongClick = {}),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        SquircleAppIcon(bitmap = appsCache.getCachedIcon(app.packageName), label = app.label, iconSize = iconSizeDp.coerceIn(32, 72).dp)
        if (showLabel) Text(app.label, color = OneIslandColors.TextPrimary, fontSize = 10.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
    }
}

private fun decodeLauncherWallpaper(context: android.content.Context, uri: Uri): Bitmap? = runCatching {
    context.contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it) }
}.getOrNull()

private fun formatClockTime(): String = SimpleDateFormat("HH:mm", Locale.getDefault()).format(Date())
private fun formatDateSubtitle(): String = SimpleDateFormat("EEEE, MMM d", Locale.getDefault()).format(Date())
'''

if "private fun AppSearchDrawerSheet(" not in s:
    s += helpers

activity.write_text(s)


# The core-ui library calls ConnectivityManager.activeNetwork and
# getNetworkCapabilities; declare the normal permission in this module so
# its own lint task can validate those calls (and merge it into the app).
core_ui_manifest = root / "core-ui/src/main/AndroidManifest.xml"
core_ui_manifest.parent.mkdir(parents=True, exist_ok=True)
core_ui_manifest.write_text("""<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
</manifest>
""")

quick_panel_manifest = root / "feature-quick-panel/src/main/AndroidManifest.xml"
quick_panel_manifest.parent.mkdir(parents=True, exist_ok=True)
quick_panel_manifest.write_text("""<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
</manifest>
""")

print("Applied full OneIsland launcher source repair.")
