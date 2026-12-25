import QtQuick
import QtQuick.Controls.Basic

AbstractButton {
    id: control
    property string glyph: "orbit"
    property string hint: ""
    property color tint: "#afbdcb"
    property color accent: "#5deaff"
    property int iconSize: 18
    property bool selected: false
    property bool danger: false
    implicitWidth: 34
    implicitHeight: 34
    hoverEnabled: true
    Accessible.name: hint
    ToolTip.visible: hovered && hint !== ""
    ToolTip.text: hint
    ToolTip.delay: 550
    background: Rectangle {
        radius: control.danger ? 0 : 9
        color: control.danger && control.hovered ? "#cc3c51" :
               control.selected ? Qt.alpha(control.accent, .13) :
               control.hovered ? "#1cffffff" : "transparent"
        border.width: control.visualFocus ? 1 : 0
        border.color: control.accent
        Behavior on color { ColorAnimation { duration: 110 } }
    }
    opacity: enabled ? 1 : .31
    scale: pressed ? .9 : 1
    Behavior on scale { NumberAnimation { duration: 95 } }
    Glyph {
        anchors.centerIn: parent
        glyph: control.glyph
        size: control.iconSize
        tint: control.selected ? control.accent : control.hovered ? "#ffffff" : control.tint
    }
    HoverHandler {cursorShape: Qt.PointingHandCursor}
}
