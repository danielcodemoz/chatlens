import QtQuick
import QtQuick.Controls
Button {
    id: control
    property color ink: "#17243a"
    property color surface: "#ffffff"
    property color line: "#dfe5f0"
    property color accent: "#4f64db"
    property bool primary: false
    property bool selected: false
    property color primaryText: "white"
    property color selectedFill: Qt.rgba(accent.r,accent.g,accent.b,.13)
    property bool alignedLeft: false
    font.pixelSize: 14
    font.weight: Font.DemiBold
    padding: 12
    implicitHeight: 43
    background: Rectangle {
        radius: 10
        color: control.primary ? (control.down ? Qt.darker(control.accent,1.2) : control.accent) : control.selected ? control.selectedFill : control.hovered ? Qt.darker(control.surface,1.08) : control.surface
        border.color: control.primary ? control.accent : control.selected ? control.accent : control.line
        opacity: control.enabled ? 1 : .42
    }
    contentItem: Text {
        text: control.text
        textFormat: Text.PlainText
        font: control.font
        color: control.primary ? control.primaryText : control.ink
        horizontalAlignment: control.alignedLeft ? Text.AlignLeft : Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
        elide: Text.ElideRight
        opacity: control.enabled ? 1 : .5
    }
}
