import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

ApplicationWindow {
    id: win
    visible: true
    width: Math.min(1250, Screen.desktopAvailableWidth - 32)
    height: Math.min(792, Screen.desktopAvailableHeight - 40)
    minimumWidth: 740
    minimumHeight: 520
    flags: Qt.Window | Qt.FramelessWindowHint
    color: "#090e15"
    font.family: "Segoe UI"
    title: "Twin NEXUS 5.0 · Design preview"
    property int mode: 0
    readonly property var modes: [
        {label:"Gaming", icon:"game", accent:"#55e5ff", info:"Live system usage and background tab sleep"},
        {label:"Security", icon:"shield", accent:"#5defb8", info:"Separate temporary session and blocked permissions"},
        {label:"Developer", icon:"code", accent:"#bca2ff", info:"Documentation and developer resources"},
        {label:"Focus", icon:"focus", accent:"#f4ce96", info:"Minimal workspace with a 25-minute timer"}
    ]
    readonly property var selected: modes[mode]
    readonly property color accent: selected.accent
    readonly property var space: [gamingSpace, securitySpace, developerSpace, focusSpace][mode]
    readonly property var web: space ? space.web : null
    readonly property bool home: !web
    property bool artwork: true
    property bool showStats: true
    property bool twentyFour: true
    property bool rail: true
    property string panel: ""
    property var reading: [0, 0]
    property var samples: []
    property date now: new Date()
    property double finishAt: 0
    readonly property int left: Math.max(0, Math.ceil((finishAt - now.getTime()) / 1000))
    readonly property var actions: [
        ["New tab", "plus", "Ctrl+T", () => newTab()],
        ["Switch workspace", "grid", "Ctrl+1–4", () => show("Workspaces")],
        ["Bookmarks", "bookmark", "Ctrl+B", () => show("Bookmarks")],
        ["Toggle sidebar", "panel", "Ctrl+\\", () => rail = !rail],
        ["Mute or unmute workspace", "volume", "", () => space.muted = !space.muted],
        ["Appearance", "settings", "", () => show("Appearance")],
        ["About this preview", "orbit", "", () => show("About")]
    ]

    function updateStats() {
        reading = desktop.usage()
        samples = samples.slice(-29).concat([reading[0]])
    }
    function switchMode(i) {
        overlay.close()
        mode = i
        if (home) landing.focusSearch()
        else web.forceActiveFocus()
    }
    function newTab() {
        space.add()
        landing.focusSearch()
    }
    function visit(input) {
        const target = desktop.address(input)
        if (target) space.open(target)
    }
    function show(name) {
        panel = name
        command.clear()
        overlay.open()
        if (name === "Commands") command.forceActiveFocus()
    }
    function maximize() {
        visibility === Window.Maximized ? showNormal() : showMaximized()
    }
    Timer {interval: 1000; running: true; repeat: true; onTriggered: win.now = new Date()}
    Timer {
        interval: 2000
        running: win.mode === 0 && win.showStats && win.home && win.visibility !== Window.Minimized
        repeat: true
        triggeredOnStart: true
        onTriggered: win.updateStats()
    }
    Shortcut {sequence:"Ctrl+T"; onActivated: win.newTab()}
    Shortcut {sequence:"Ctrl+W"; onActivated: win.space.remove(win.space.current)}
    Shortcut {sequence:"Ctrl+L"; onActivated: {address.forceActiveFocus(); address.selectAll()}}
    Shortcut {sequence:"Ctrl+R"; onActivated: {if(win.web) win.web.reload()}}
    Shortcut {sequence:"Ctrl+Shift+P"; onActivated: win.show("Commands")}
    Shortcut {sequence:"Ctrl+B"; onActivated: win.show("Bookmarks")}
    Shortcut {sequence:"Ctrl+\\"; onActivated: win.rail = !win.rail}
    Shortcut {sequence:"Ctrl+Tab"; onActivated: win.space.current = (win.space.current+1)%win.space.tabs.length}
    Shortcut {sequence:"Ctrl+1"; onActivated: win.switchMode(0)}
    Shortcut {sequence:"Ctrl+2"; onActivated: win.switchMode(1)}
    Shortcut {sequence:"Ctrl+3"; onActivated: win.switchMode(2)}
    Shortcut {sequence:"Ctrl+4"; onActivated: win.switchMode(3)}
    Rectangle {
        id: sidebar
        width: win.rail && win.mode !== 3 ? 62 : 0
        height: parent.height
        color:"#0b111a"
        clip: true
        Behavior on width {NumberAnimation {duration: 170; easing.type: Easing.OutCubic}}
        Rectangle {anchors.right:parent.right; width:1; height:parent.height; color:"#192330"}
        Column {
            width:62
            spacing:9
            Tool {width:44; height:48; x:9; glyph:"twin"; tint:win.accent; iconSize:30; hint:"About Twin NEXUS"; onClicked:win.show("About")}
            Rectangle {width:28; height:1; x:17; color:"#223040"}
            Item {width:1; height:1}
            Repeater {
                model:win.modes
                delegate: Item {
                    required property var modelData
                    required property int index
                    width:62; height:42
                    Rectangle {anchors.verticalCenter:parent.verticalCenter; width:3; height:22; radius:1.5; color:win.accent; visible:index===win.mode}
                    Tool {
                        objectName:"mode"+index
                        anchors.centerIn:parent; width:42; height:42; iconSize:21
                        glyph:modelData.icon; hint:modelData.label+"   Ctrl+"+(index+1)
                        selected:index===win.mode; accent:win.accent
                        onClicked:win.switchMode(index)
                    }
                }
            }
        }
        Column {
            x:10; anchors.bottom:parent.bottom; anchors.bottomMargin:12; spacing:6
            Tool {width:42; height:40; glyph:"bookmark"; hint:"Session bookmarks"; onClicked:win.show("Bookmarks")}
            Tool {width:42; height:40; glyph:"terminal"; hint:"Commands   Ctrl+Shift+P"; onClicked:win.show("Commands")}
            Tool {width:42; height:40; glyph:"settings"; hint:"Appearance"; onClicked:win.show("Appearance")}
        }
    }
    Item {
        id: shell
        anchors {left:sidebar.right; right:parent.right; top:parent.top; bottom:parent.bottom}
        Rectangle {
            id: strip
            height:46; width:parent.width; color:"#090e15"
            MouseArea {
                anchors.fill:parent
                onDoubleClicked:win.maximize()
                onPressed:win.startSystemMove()
            }
            Row {
                id: branding
                anchors {left:parent.left; leftMargin:16; verticalCenter:parent.verticalCenter}
                spacing:8
                Glyph {visible:!win.rail || win.mode===3; glyph:"twin"; size:22; tint:win.accent; anchors.verticalCenter:parent.verticalCenter}
                Text {text:"NEXUS"; font.pixelSize:12; font.weight:Font.Bold; font.letterSpacing:2.3; color:"#c5d5e5"; anchors.verticalCenter:parent.verticalCenter}
            }
            ListView {
                id: tabs
                objectName:"tabs"
                anchors {left:branding.right; leftMargin:19; bottom:parent.bottom}
                height:39
                width:Math.min(count*197,controls.x-x-54)
                orientation:ListView.Horizontal
                clip:true
                model:win.space ? win.space.tabs : []
                currentIndex:win.space ? win.space.current : -1
                highlightMoveDuration:100
                onCountChanged:Qt.callLater(() => tabs.positionViewAtIndex(tabs.currentIndex,ListView.Contain))
                delegate: Rectangle {
                    id: tabBox
                    required property var modelData
                    required property int index
                    width:Math.min(197,Math.max(138,tabs.width/Math.max(1,tabs.count)))
                    height:39
                    topLeftRadius:11; topRightRadius:11
                    color:ListView.isCurrentItem ? "#151e2a" : hover.hovered ? "#101823" : "transparent"
                    HoverHandler {id:hover}
                    TapHandler {onTapped:win.space.current=index}
                    TapHandler {acceptedButtons:Qt.MiddleButton; onTapped:win.space.remove(index)}
                    Glyph {
                        id: tabIcon
                        x:13; anchors.verticalCenter:parent.verticalCenter
                        glyph:"orbit"; size:17; tint:tabBox.ListView.isCurrentItem ? win.accent : "#98aec4"
                    }
                    Text {
                        anchors {left:tabIcon.right; leftMargin:9; right:closeTab.left; verticalCenter:parent.verticalCenter}
                        text:tabBox.modelData ? tabBox.modelData.label : ""
                        color:tabBox.ListView.isCurrentItem ? "#e3eef9":"#a1b0bf"
                        elide:Text.ElideRight; font.pixelSize:13; textFormat:Text.PlainText
                    }
                    Tool {
                        id:closeTab
                        anchors {right:parent.right; rightMargin:6; verticalCenter:parent.verticalCenter}
                        width:26; height:26; glyph:"close"; iconSize:14; hint:"Close tab"
                        onClicked:win.space.remove(index)
                    }
                }
            }
            Tool {objectName:"newTab"; x:tabs.x+tabs.width+5; y:8; glyph:"plus"; hint:"New tab   Ctrl+T"; onClicked:win.newTab()}
            Row {
                id: controls
                anchors.right:parent.right
                Tool {width:44; height:43; glyph:"minus"; hint:"Minimize"; onClicked:win.showMinimized()}
                Tool {width:44; height:43; glyph:"square"; iconSize:16; hint:"Maximize or restore"; onClicked:win.maximize()}
                Tool {width:46; height:43; glyph:"close"; danger:true; hint:"Close"; onClicked:win.close()}
            }
        }
        Rectangle {
            id: toolbar
            anchors.top:strip.bottom; width:parent.width; height:54; color:"#151e2a"
            RowLayout {
                anchors {fill:parent; leftMargin:10; rightMargin:14}
                spacing:3
                Tool {glyph:"panel"; visible:win.mode!==3; hint:"Toggle sidebar"; onClicked:win.rail=!win.rail}
                Tool {glyph:"back"; hint:"Back"; enabled:!!win.web && win.web.canGoBack; onClicked:win.web.goBack()}
                Tool {glyph:"forward"; hint:"Forward"; enabled:!!win.web && win.web.canGoForward; onClicked:win.web.goForward()}
                Tool {glyph:win.web && win.web.loading ? "close":"reload"; hint:"Reload or stop"; enabled:!!win.web; onClicked:win.web.loading ? win.web.stop():win.web.reload()}
                Tool {glyph:"home"; hint:"New tab page"; onClicked:win.newTab()}
                Rectangle {
                    Layout.fillWidth:true; Layout.preferredHeight:36; Layout.leftMargin:7; Layout.rightMargin:6
                    radius:10; color:"#0a111b"; border.color:address.activeFocus ? win.accent:"#242f3e"
                    Glyph {x:12; anchors.verticalCenter:parent.verticalCenter; glyph:win.web && win.web.url.toString().startsWith("https://") ? "lock":"search"; size:15; tint:"#93a5b9"}
                    TextField {
                        id:address
                        objectName:"address"
                        anchors {fill:parent; leftMargin:33; rightMargin:35}
                        font.pixelSize:13; color:"#e4f0fd"; placeholderTextColor:"#9dafc2"; background:null
                        placeholderText:activeFocus ? "Search or enter an address":"twin://new-tab"
                        selectByMouse:true; selectionColor:"#215d72"
                        Binding {target:address; property:"text"; value:win.web ? win.web.url.toString():""; when:!address.activeFocus; restoreMode:Binding.RestoreNone}
                        onAccepted: {let input=text; focus=false; win.visit(input)}
                        Keys.onEscapePressed:focus=false
                    }
                    Tool {
                        anchors.right:parent.right; anchors.verticalCenter:parent.verticalCenter
                        glyph:"star"; iconSize:16; hint:win.home ? "Session bookmarks":"Toggle bookmark"
                        selected:!!win.web && win.space.saved.includes(win.web.url.toString())
                        accent:win.accent
                        onClicked:win.home ? win.show("Bookmarks") : win.space.bookmark()
                    }
                }
                Tool {
                    glyph:win.space && win.space.muted ? "mute":"volume"
                    hint:"Mute or unmute workspace"; selected:!!win.space && win.space.muted
                    accent:win.accent; onClicked:win.space.muted=!win.space.muted
                }
                Button {
                    id:picker
                    objectName:"workspacePicker"
                    Layout.leftMargin:6; Layout.preferredHeight:34; Layout.preferredWidth:133
                    onClicked:win.show("Workspaces")
                    background:Rectangle {radius:9; color:Qt.alpha(win.accent,picker.hovered?.16:.075); border.color:Qt.alpha(win.accent,.26)}
                    contentItem:Row {
                        spacing:8; leftPadding:6
                        Glyph {glyph:win.selected.icon; tint:win.accent; size:17; anchors.verticalCenter:parent.verticalCenter}
                        Text {text:win.selected.label; font.pixelSize:13; font.weight:Font.DemiBold; color:win.accent; anchors.verticalCenter:parent.verticalCenter}
                        Glyph {glyph:"chevron"; tint:win.accent; size:14; anchors.verticalCenter:parent.verticalCenter}
                    }
                }
            }
        }
        Item {
            id: viewport
            anchors {left:parent.left; right:parent.right; top:toolbar.bottom; bottom:parent.bottom}
            clip:true
            Landing {id:landing; shellWindow:win; visible:win.home; anchors.fill:parent}
            Workspace { id:gamingSpace; anchors.fill:parent; visible:win.mode===0; gaming:true }
            Workspace { id:securitySpace; anchors.fill:parent; visible:win.mode===1 }
            Workspace { id:developerSpace; anchors.fill:parent; visible:win.mode===2 }
            Workspace { id:focusSpace; anchors.fill:parent; visible:win.mode===3 }
            Rectangle {
                height:2; color:win.accent
                visible:!!win.web && win.web.loading
                width:win.web ? parent.width*win.web.loadProgress/100 : 0
            }
        }
    }
    Popup {
        id:overlay
        objectName:"panelPopup"
        anchors.centerIn:Overlay.overlay
        width:430; padding:20; modal:true; focus:true
        closePolicy:Popup.CloseOnEscape | Popup.CloseOnPressOutside
        background:Rectangle {radius:18; color:"#101a27"; border.color:"#2c3c4e"}
        Overlay.modal:Rectangle {color:"#85030912"}
        enter:Transition {NumberAnimation {property:"opacity"; from:0; to:1; duration:115}}
        contentItem:Column {
            spacing:8
            RowLayout {
                width:parent.width
                Text {text:win.panel; font.pixelSize:19; font.weight:Font.DemiBold; color:"#edf7ff"; Layout.fillWidth:true}
                Tool {glyph:"close"; hint:"Close"; onClicked:overlay.close()}
            }
            TextField {
                id:command
                visible:win.panel==="Commands"
                width:parent.width; height:40; color:"white"; font.pixelSize:14; leftPadding:12
                placeholderText:"Find a command"; placeholderTextColor:"#9dafc2"
                background:Rectangle {color:"#080f18"; radius:8; border.color:win.accent}
                onAccepted: {
                    const action=win.actions.find(a=>a[0].toLowerCase().includes(text.toLowerCase()))
                    if(action){overlay.close();action[3]()}
                }
            }
            ListView {
                width:parent.width
                height:Math.min(contentHeight,win.height-205)
                spacing:8
                clip:true
                visible:count>0
                ScrollBar.vertical:ScrollBar {policy:ScrollBar.AsNeeded}
                model:win.panel==="Workspaces" ? win.modes.map((m,i)=>[m.label,m.icon,"Ctrl+"+(i+1),()=>win.switchMode(i),m.info]) :
                      win.panel==="Commands" ? win.actions.filter(a=>a[0].toLowerCase().includes(command.text.toLowerCase())) :
                      win.panel==="Bookmarks" && win.space ? win.space.saved.map(s=>[s,"bookmark","",()=>win.space.open(s)]) : []
                delegate:Button {
                    id:choice
                    required property var modelData
                    width:ListView.view.width; height:modelData[4]?61:39
                    background:Rectangle {color:choice.hovered?"#243546":"#172332"; radius:9}
                    contentItem:RowLayout {
                        spacing:10
                        Glyph {glyph:modelData[1]; tint:win.accent; Layout.leftMargin:7; Layout.preferredWidth:18; Layout.preferredHeight:18}
                        Column {
                            Layout.fillWidth:true; spacing:3
                            Text {width:parent.width; text:choice.modelData[0]; textFormat:Text.PlainText; elide:Text.ElideRight; color:"#ebf3ff"; font.pixelSize:13}
                            Text {visible:!!modelData[4]; text:modelData[4]||""; color:"#aabcd2"; font.pixelSize:11}
                        }
                        Text {text:modelData[2]; color:"#aabdd1"; font.pixelSize:11; Layout.rightMargin:5}
                    }
                    onClicked:{let action=modelData[3]; overlay.close(); action()}
                }
            }
            Repeater {
                model:win.panel==="Appearance" ? [["Show landscape","artwork"],["System usage in Gaming","showStats"],["24-hour clock","twentyFour"]] : []
                delegate:Switch {
                    id:setting
                    required property var modelData
                    width:parent.width; text:modelData[0]; checked:win[modelData[1]]
                    height:40
                    contentItem:Text {
                        leftPadding:4; verticalAlignment:Text.AlignVCenter
                        text:setting.text; color:"#d9e8f6"; font.pixelSize:14
                    }
                    indicator:Rectangle {
                        anchors {right:parent.right; rightMargin:4; verticalCenter:parent.verticalCenter}
                        width:40; height:22; radius:11
                        color:setting.checked ? win.accent : "#435161"
                        Rectangle {
                            y:3; x:setting.checked?21:3; width:16; height:16; radius:8
                            color:setting.checked?"#10202a":"#c7d8e6"
                            Behavior on x {NumberAnimation {duration:125}}
                        }
                    }
                    onClicked:win[modelData[1]]=checked
                }
            }
            Text {
                width:parent.width; wrapMode:Text.WordWrap; font.pixelSize:13; color:"#b5c8db"; lineHeight:1.35
                visible:text!==""
                text:win.panel==="About" ? "Twin Browser 5.0 · NEXUS prototype\n\nEach workspace uses a separate in-memory profile. Bookmarks and sessions clear at exit. Website permissions are denied in this preview. Use Ctrl+Shift+P for commands." :
                     win.panel==="Bookmarks" && win.space && !win.space.saved.length ? "Select the star on a web page to save it here for this session." :
                     win.panel==="Workspaces" ? "Each workspace keeps its own tabs and temporary web data." :
                     win.panel==="Appearance" ? "Focus mode always hides the landscape." : ""
            }
        }
    }

    Repeater {
        model:[Qt.LeftEdge,Qt.TopEdge,Qt.RightEdge,Qt.BottomEdge,Qt.TopEdge|Qt.LeftEdge,Qt.TopEdge|Qt.RightEdge,Qt.BottomEdge|Qt.RightEdge,Qt.BottomEdge|Qt.LeftEdge]
        delegate:MouseArea {
            required property int modelData
            visible:win.visibility!==Window.Maximized
            width:modelData & (Qt.LeftEdge|Qt.RightEdge) ? 5 : parent.width
            height:modelData & (Qt.TopEdge|Qt.BottomEdge) ? 5 : parent.height
            x:modelData & Qt.RightEdge ? parent.width-width:0
            y:modelData & Qt.BottomEdge ? parent.height-height:0
            cursorShape:width>5?Qt.SizeVerCursor:height>5?Qt.SizeHorCursor:
                        (modelData===(Qt.TopEdge|Qt.LeftEdge)||modelData===(Qt.BottomEdge|Qt.RightEdge))?Qt.SizeFDiagCursor:Qt.SizeBDiagCursor
            onPressed:win.startSystemResize(modelData)
        }
    }
}
