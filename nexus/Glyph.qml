import QtQuick

Image {
    property string glyph: "orbit"
    property color tint: "#b3c3d2"
    property int size: 18
    width: size
    height: size
    source: "image://symbols/" + glyph + "/" + tint.toString().slice(-6)
    mipmap: true
    smooth: true
}
