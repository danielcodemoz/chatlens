import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
Rectangle {
    id: card
    property var row
    property color surface: "#ffffff"
    property color line: "#dfe5f0"
    property color ink: "#17243a"
    property color muted: "#647084"
    property color accent: "#4f64db"
    property bool selectable: false
    property bool selected: false
    property string language: "pt"
    signal selectionChanged(int messageId,bool checked)
    radius: 12
    color: surface
    border.color: selected ? accent : line
    implicitHeight: content.implicitHeight+24
    ColumnLayout {
        id: content
        anchors.left: parent.left; anchors.right: parent.right; anchors.top: parent.top
        anchors.margins: 12
        spacing: 7
        RowLayout {
            Layout.fillWidth: true
            Rectangle {
                width: 34; height: 34; radius: 10
                color: Qt.rgba(card.accent.r,card.accent.g,card.accent.b,.14)
                Text { anchors.centerIn: parent; text: String(card.row.sender||"?").slice(0,1).toUpperCase(); color:card.accent; font.bold: true; font.pixelSize:15 }
            }
            ColumnLayout {
                Layout.fillWidth: true; spacing:2
                Text { Layout.fillWidth:true;text:card.row.sender||"—";color:card.ink;font.pixelSize:15;font.bold:true;elide:Text.ElideRight;textFormat:Text.PlainText }
                Text { Layout.fillWidth:true;text:(card.row.platform||"")+" · "+(card.row.chat||"")+" · "+(card.row.raw_time||"");color:card.muted;font.pixelSize:12;wrapMode:Text.WrapAnywhere;textFormat:Text.PlainText }
            }
            CheckBox {
                visible:card.selectable
                checked:card.selected
                text:""
                Accessible.name: card.language==="pt" ? "Seleccionar excerto" : "Select excerpt"
                onClicked:card.selectionChanged(card.row.id,checked)
            }
            Button {
                visible: !!card.row && card.row.id!==undefined
                text: card.language==="pt" ? "Copiar" : "Copy"
                implicitHeight: 30
                Accessible.name: card.language==="pt" ? "Copiar citação" : "Copy citation"
                onClicked: controller.copy_citation(card.row.id)
                contentItem: Text { text: parent.text; color: card.ink; font.pixelSize: 12; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                background: Rectangle { radius: 8; color: card.surface; border.color: card.line }
            }
        }
        Text { Layout.fillWidth:true; text:card.row.body||"";color:card.ink;font.pixelSize:15;lineHeight:1.2;wrapMode:Text.WrapAnywhere;textFormat:Text.PlainText }
        Rectangle { Layout.fillWidth:true;height:1;color:card.line }
        Text { Layout.fillWidth:true;text:(card.language==="pt"?"Fonte: ":"Source: ")+(card.row.source||"")+" · "+(card.row.locator||"")+"\nUTC: "+(card.row.time_utc||"");color:card.muted;font.pixelSize:11;wrapMode:Text.WrapAnywhere;textFormat:Text.PlainText }
    }
}
