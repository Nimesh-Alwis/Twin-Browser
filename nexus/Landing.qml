import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

Item {
    id: screen
    required property var shellWindow
    readonly property var app: shellWindow
    readonly property bool small: height < 550
    readonly property var links: [
        [["Discord","discord","#8995ff","discord.com"],["Steam","steam","#b4e2ff","store.steampowered.com"],
         ["Twitch","twitch","#b38afa","twitch.tv"],["YouTube","youtube","#ff5360","youtube.com"],
         ["GitHub","github","#e2eaf8","github.com"],["Reddit","reddit","#ff935f","reddit.com"]],
        [["CISA","shield","#64f7be","www.cisa.gov"],["OWASP","book","#adcfef","owasp.org"],
         ["NIST","lock","#a9b8ff","www.nist.gov"],["Qt Docs","code","#91f0bc","doc.qt.io"]],
        [["GitHub","github","#ecf3ff","github.com"],["Qt Docs","code","#93eac7","doc.qt.io"],
         ["MDN","book","#8ec4ff","developer.mozilla.org"],["Python","terminal","#ffd269","docs.python.org"]]
    ]
    function focusSearch() {query.clear();query.forceActiveFocus()}
    onVisibleChanged:if(visible) focusSearch()
    Component.onCompleted:focusSearch()
    Image {
        anchors.fill:parent
        source:"horizon.png"
        fillMode:Image.PreserveAspectCrop
        verticalAlignment:Image.AlignTop
        opacity:app.artwork && app.mode!==3 ? 1:0
        Behavior on opacity {NumberAnimation {duration:210}}
    }
    Rectangle {
        anchors.fill:parent
        color:app.mode===1?"#3310342a":app.mode===2?"#35220e42":"transparent"
        Behavior on color {ColorAnimation {duration:220}}
    }
    Rectangle {
        height:120; width:parent.width; anchors.bottom:parent.bottom
        gradient:Gradient {
            GradientStop {position:0;color:"#00040a12"}
            GradientStop {position:1;color:"#df040a12"}
        }
    }
    Column {
        id: central
        anchors.centerIn:parent
        anchors.verticalCenterOffset:screen.small ? -12:-26
        width:Math.min(630,screen.width-96)
        spacing:0
        Text {
            anchors.horizontalCenter:parent.horizontalCenter
            text:Qt.formatDate(app.now,"dddd, d MMMM").toUpperCase()
            font.pixelSize:screen.small?11:12; font.letterSpacing:3.1; font.weight:Font.DemiBold
            color:"#cef0ff"
        }
        Row {
            anchors.horizontalCenter:parent.horizontalCenter
            height:screen.small?94:128
            spacing:2
            Repeater {
                model:3
                delegate:Text {
                    required property int index
                    anchors.verticalCenter:parent.verticalCenter
                    readonly property int hour:app.now.getHours()
                    text:index===0 ? String(app.twentyFour?hour:(hour%12||12)).padStart(2,"0") :
                         index===1?":":Qt.formatTime(app.now,"mm")
                    color:index===1?app.accent:"#f0f8ff"
                    font.family:"Segoe UI Light"
                    font.pixelSize:screen.small?76:104
                    font.letterSpacing:index===1 ? 0:-3
                }
            }
            Text {visible:!app.twentyFour; anchors.verticalCenter:parent.verticalCenter; text:Qt.formatTime(app.now,"AP"); color:app.accent; font.pixelSize:14}
        }
        Item {width:1; height:screen.small?11:19}
        Rectangle {
            id:searchBox
            width:parent.width; height:screen.small?51:59; radius:17
            color:query.activeFocus?"#ed101e2c":"#e50f1c2b"
            border.color:query.activeFocus ? Qt.alpha(app.accent,.64):"#495a6b"
            Behavior on border.color {ColorAnimation{duration:150}}
            Rectangle {
                anchors.fill:parent; anchors.margins:-4; radius:21
                color:"transparent"; border.width:4; border.color:Qt.alpha(app.accent,.065)
                visible:query.activeFocus
            }
            Glyph {x:20; anchors.verticalCenter:parent.verticalCenter; glyph:"search"; size:21; tint:"#aec9dd"}
            TextField {
                id:query
                objectName:"searchInput"
                anchors {fill:parent; leftMargin:51; rightMargin:60}
                font.pixelSize:16; color:"#e5f4ff"; placeholderTextColor:"#b1c3d4"; background:null
                placeholderText:"Search the web or enter an address"
                selectByMouse:true; selectionColor:"#215d72"
                onAccepted:app.visit(text)
            }
            Tool {
                anchors.right:parent.right; anchors.rightMargin:12; anchors.verticalCenter:parent.verticalCenter
                width:35; height:35; iconSize:21; glyph:"forward"; hint:"Go"; tint:app.accent
                onClicked:if(query.text.trim()) app.visit(query.text); else query.forceActiveFocus()
            }
        }
        Item {width:1; height:screen.small?22:34}
        Row {
            anchors.horizontalCenter:parent.horizontalCenter
            spacing:Math.min(28,(central.width-6*70)/5)
            Repeater {
                model:screen.links[app.mode] || []
                delegate:AbstractButton {
                    id:link
                    required property var modelData
                    width:70; height:77; hoverEnabled:true; Accessible.name:modelData[0]
                    onClicked:app.visit(modelData[3])
                    HoverHandler {cursorShape:Qt.PointingHandCursor}
                    Rectangle {
                        anchors.horizontalCenter:parent.horizontalCenter
                        width:50; height:50; radius:15
                        y:link.hovered?-4:0
                        color:link.hovered?"#223345":"#ed101d2b"
                        border.color:link.hovered||link.visualFocus?app.accent:"#394859"
                        Behavior on y {NumberAnimation{duration:140;easing.type:Easing.OutCubic}}
                        Glyph {anchors.centerIn:parent; glyph:link.modelData[1]; tint:link.modelData[2]; size:24}
                    }
                    Text {
                        anchors.horizontalCenter:parent.horizontalCenter; anchors.bottom:parent.bottom
                        text:link.modelData[0]; color:"#f0f6ff"; font.pixelSize:13; font.weight:Font.Medium
                        style:Text.Outline; styleColor:"#66041019"
                    }
                }
            }
        }
        Button {
            visible:app.mode===3; anchors.horizontalCenter:parent.horizontalCenter
            width:200; height:44
            background:Rectangle {radius:12; color:"#17212e"; border.color:"#4b4c49"}
            contentItem:Text {
                horizontalAlignment:Text.AlignHCenter; verticalAlignment:Text.AlignVCenter
                color:app.accent; font.pixelSize:14
                text:app.left>0 ? "Stop  ·  "+Math.floor(app.left/60)+":"+String(app.left%60).padStart(2,"0") :
                     app.finishAt>0 ? "Done  ·  Start again":"Start 25 min focus"
            }
            onClicked:app.finishAt=app.left>0?0:Date.now()+1500000
        }
    }
    Row {
        anchors {left:parent.left; leftMargin:26; bottom:parent.bottom; bottomMargin:23}
        spacing:13
        visible:app.mode===0 && app.showStats
        Glyph {glyph:"cpu"; tint:app.accent; size:17}
        Text {text:"CPU  "+app.reading[0]+"%"; color:"#dff4ff"; font.family:"Consolas"; font.pixelSize:13}
        Canvas {
            id:trace
            width:74; height:18
            property var points:app.samples
            onPointsChanged:requestPaint()
            onPaint:{
                const ctx=getContext("2d")
                ctx.reset()
                ctx.strokeStyle="#55e5ff"
                ctx.lineWidth=1.4
                ctx.beginPath()
                for(let i=0;i<points.length;i++){
                    const x=width-(points.length-1-i)*width/29
                    const y=height-1-points[i]*.16
                    if(i===0)ctx.moveTo(x,y);else ctx.lineTo(x,y)
                }
                ctx.stroke()
            }
        }
        Rectangle {width:1; height:16; color:"#526273"}
        Glyph {glyph:"memory"; tint:app.accent; size:17}
        Text {text:"RAM  "+app.reading[1]+"%"; color:"#dff4ff"; font.family:"Consolas"; font.pixelSize:13}
    }
    Row {
        anchors {left:parent.left; leftMargin:25; bottom:parent.bottom; bottomMargin:23}
        spacing:9
        visible:app.mode!==0
        Glyph {glyph:app.selected.icon; tint:app.accent}
        Text {
            color:"#d7e8f6"; font.pixelSize:13
            text:app.mode===1?"Temporary profile   /   Site permissions blocked":app.mode===2?"Developer workspace":"Focus workspace"
        }
    }
    Button {
        id:customize
        anchors {right:parent.right; rightMargin:21; bottom:parent.bottom; bottomMargin:15}
        width:125; height:36
        onClicked:app.show("Appearance")
        background:Rectangle {radius:11; color:customize.hovered?"#29394c":"#b712202e"; border.color:"#334759"}
        contentItem:Row {
            leftPadding:9; spacing:9
            Glyph {glyph:"settings"; size:16; anchors.verticalCenter:parent.verticalCenter}
            Text {text:"Customize"; font.pixelSize:13; color:"#e1eaf4"; anchors.verticalCenter:parent.verticalCenter}
        }
    }
}
