import QtQuick
import QtQuick.Layouts
Rectangle {
    id: card
    property string title: ""
    property string value: ""
    property string caption: ""
    property color surface: "#ffffff"
    property color line: "#dfe5f0"
    property color ink: "#17243a"
    property color muted: "#647084"
    property color accent: "#4f64db"
    radius: 15; color: surface; border.color:line; implicitHeight:126
    ColumnLayout {
        anchors.fill: parent; anchors.margins: 18; spacing:5
        Text { Layout.fillWidth:true;text:card.title;color:card.muted;font.pixelSize:13;font.weight:Font.DemiBold;wrapMode:Text.Wrap }
        Text { Layout.fillWidth:true;text:card.value;color:card.accent;font.pixelSize:32;font.bold:true;elide:Text.ElideRight }
        Text { Layout.fillWidth:true;text:card.caption;color:card.muted;font.pixelSize:12;wrapMode:Text.Wrap }
    }
}
