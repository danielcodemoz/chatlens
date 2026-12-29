import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Window
ApplicationWindow {
    id: win
    objectName: "chatlensWindow"
    visible: true; width: 1260; height: 830; minimumWidth: 640; minimumHeight: 420
    title: "ChatLens"
    property var v: controller.view
    property bool dark: v.theme==="dark"
    property color bg: dark ? "#0b1528" : "#f3f8f7"
    property color surface: dark ? "#12243b" : "#ffffff"
    property color panel: dark ? "#172e47" : "#f9fbff"
    property color ink: dark ? "#eff8ff" : "#102441"
    property color muted: dark ? "#b9cce0" : "#496179"
    property color line: dark ? "#2b4761" : "#d7e5eb"
    property color accent: dark ? "#91c0ff" : "#174bd2"
    property color teal: dark ? "#66ddd4" : "#00756e"
    property color navSurface: dark ? "#0a1730" : "#11294c"
    property color navInk: "#f7f6f3"
    property color navAccent: "#52e5cd"
    property color supervise: "#18cfc9"
    property bool compact: width<980
    color: bg
    font.family: "Segoe UI"
    font.pixelSize: 14
    palette.windowText: ink
    palette.text: ink
    palette.buttonText: ink
    palette.base: panel
    palette.window: bg
    palette.button: surface
    palette.highlight: accent
    palette.highlightedText: dark ? "#0e2242" : "white"
    function t(pt,en) { return v.language==="pt" ? pt : en }
    function heading(page) {
        switch(page) {
        case "home": return t("Visão geral","Overview")
        case "archive": return t("Conversas","Conversations")
        case "search": return t("Pesquisa inteligente","Smart search")
        case "ask": return t("Perguntar ao arquivo","Ask the archive")
        case "import": return t("Importar conversas","Import conversations")
        case "visual": return t("Agente visual","Visual agent")
        case "settings": return t("Definições","Settings")
        default:return t("Sobre o ChatLens","About ChatLens")
        }
    }
    function selectedIndex() {
        if (v.selectedChat===-1) return 0
        for(let i=0;i<v.chats.length;i++) if(v.chats[i].id===v.selectedChat)return i+1
        return 0
    }
    function scopeModel() {return [{id:-1,title:t("Todas as conversas","All conversations")}].concat(v.chats||[])}
    onActiveChanged: controller.foreground(active)
    onClosing: controller.visual_stop()
    Shortcut { sequence: "Ctrl+F"; onActivated: { controller.set_page("search"); searchFocus.restart() } }
    Shortcut { sequence: "Ctrl+1"; onActivated: controller.set_page("home") }
    Shortcut { sequence: "Ctrl+2"; onActivated: controller.set_page("archive") }
    Shortcut { sequence: "Ctrl+3"; onActivated: controller.set_page("search") }
    Shortcut { sequence: "Ctrl+4"; onActivated: controller.set_page("ask") }
    Shortcut { sequence: "Ctrl+5"; onActivated: controller.set_page("import") }
    Shortcut { sequence: "Ctrl+D"; onActivated: controller.theme(win.dark?"light":"dark") }
    Shortcut { sequence: "Ctrl+L"; onActivated: controller.language(win.v.language==="pt"?"en":"pt") }
    Timer { id: searchFocus; interval: 80; onTriggered: { const field=win.v.page==="search" && pageLoader.item && pageLoader.item.queryField; if(field) field.forceActiveFocus() } }
    component Btn: UiButton { ink:win.ink;surface:win.surface;line:win.line;accent:win.accent;primaryText:win.dark?"#0e2242":"white" }
    component Head: Text { color:win.ink;font.pixelSize:19;font.weight:Font.DemiBold;textFormat:Text.PlainText;wrapMode:Text.Wrap }
    component Muted: Text { color:win.muted;font.pixelSize:13;lineHeight:1.15;textFormat:Text.PlainText;wrapMode:Text.WrapAnywhere }
    component Copy: Text { color:win.ink;font.pixelSize:15;lineHeight:1.2;textFormat:Text.PlainText;wrapMode:Text.WrapAnywhere }
    component Field: TextField {
        color:win.ink; placeholderTextColor:win.muted;font.pixelSize:14; padding:11;selectByMouse:true
        implicitHeight:44;background:Rectangle{radius:9;color:win.panel;border.color:parent.activeFocus?win.accent:win.line}
    }
    component Choice: ComboBox {
        implicitHeight:42
        font.pixelSize:14
        leftPadding:12;rightPadding:33
        contentItem:Text { text:parent.displayText;color:win.ink;font:parent.font;verticalAlignment:Text.AlignVCenter;elide:Text.ElideRight;textFormat:Text.PlainText }
        indicator:Text { x:parent.width-width-12;y:(parent.height-height)/2;text:"⌄";font.pixelSize:18;color:win.muted }
        background:Rectangle { radius:9;color:win.panel;border.color:parent.activeFocus?win.accent:win.line }
        delegate:ItemDelegate {
            required property int index
            required property var modelData
            width:parent?parent.width:160
            text:typeof modelData==="object"?modelData.title:String(modelData)
            font.pixelSize:14
            background:Rectangle{color:parent.highlighted?win.panel:win.surface}
            contentItem:Text{text:parent.text;color:win.ink;textFormat:Text.PlainText;elide:Text.ElideRight;verticalAlignment:Text.AlignVCenter;font:parent.font}
        }
    }
    component Panel: Rectangle {
        default property alias content: inside.data
        property color fill:win.surface
        property color stroke:win.line
        color:fill;border.color:stroke;radius:15
        implicitHeight:inside.implicitHeight+32
        ColumnLayout{id:inside;anchors.left:parent.left;anchors.right:parent.right;anchors.top:parent.top;anchors.margins:16;spacing:10}
    }
    component Stat: StatCard { surface:win.surface;line:win.line;ink:win.ink;muted:win.muted;accent:win.accent }
    component Msg: MessageCard { surface:win.surface;line:win.line;ink:win.ink;muted:win.muted;accent:win.accent;language:win.v.language }

    RowLayout {
        anchors.fill:parent;spacing:0
        Rectangle {
            Layout.preferredWidth:win.compact?70:230;Layout.fillHeight:true;color:win.navSurface
            gradient:Gradient{GradientStop{position:0;color:win.dark?"#0e2242":"#12315c"}GradientStop{position:1;color:win.dark?"#07152d":"#091a38"}}
            ColumnLayout {
                anchors.fill:parent;anchors.margins:win.compact?8:16;spacing:11
                RowLayout {
                    Layout.fillWidth:true;Layout.topMargin:10;spacing:10
                    Image { source:"logo.svg";Layout.preferredWidth:42;Layout.preferredHeight:42;fillMode:Image.PreserveAspectFit }
                    ColumnLayout { visible:!win.compact;Layout.fillWidth:true;spacing:2
                        Text{text:"ChatLens";color:win.navInk;font.pixelSize:23;font.bold:true}
                        Text{text:win.t("Arquivo de conversas","Conversation archive");color:"#b4cde5";font.pixelSize:11}
                    }
                }
                Muted { Layout.fillWidth:true;visible:!win.compact;text:win.t("ESPAÇO DE TRABALHO","WORKSPACE");color:"#b4cde5";font.pixelSize:11;font.bold:true;Layout.topMargin:13 }
                ScrollView {
                    id:navScroll;Layout.fillHeight:true;Layout.fillWidth:true;clip:true;ScrollBar.horizontal.policy:ScrollBar.AlwaysOff
                    ColumnLayout {
                        width:navScroll.availableWidth;spacing:win.compact?4:8
                        Repeater {
                            model:[["home","⌂",win.t("Início","Home")],["visual","◎",win.t("Agente Visual","Visual Agent")],["archive","☷",win.t("Conversas","Conversations")],["search","⌕",win.t("Evidências","Evidence")],["ask","?",win.t("Perguntar","Ask")],["import","＋",win.t("Importar","Import")],["settings","⚙",win.t("Definições","Settings")],["about","i",win.t("Sobre","About")]]
                            delegate:Btn {
                                required property var modelData
                                objectName:"nav_"+modelData[0]
                                implicitHeight:win.compact?34:43;padding:win.compact?6:12
                                surface:"#11294c";ink:win.navInk;line:"#11294c";accent:win.navAccent;selectedFill:"#16477a";alignedLeft:!win.compact
                                Layout.fillWidth:true;Layout.minimumWidth:0;Layout.preferredWidth:navScroll.availableWidth;text:modelData[1]+(win.compact?"":"   "+modelData[2]);selected:win.v.page===modelData[0]
                                Accessible.name:modelData[2];onClicked:controller.set_page(modelData[0])
                                ToolTip.visible:hovered&&win.compact;ToolTip.text:modelData[2]
                            }
                        }
                    }
                }
                Rectangle{Layout.fillWidth:true;height:1;color:"#285079"}
                Text { Layout.fillWidth:true;text:win.compact?"●":win.t("●   Arquivo offline","●   Offline archive");color:"#71d9ce";font.pixelSize:12;font.bold:true;horizontalAlignment:win.compact?Text.AlignHCenter:Text.AlignLeft }
            }
        }
        ColumnLayout {
            Layout.fillWidth:true;Layout.fillHeight:true;spacing:0
            Rectangle {
                Layout.fillWidth:true;Layout.preferredHeight:win.width<780?107:75;color:win.surface;border.color:win.line
                GridLayout {
                    anchors.fill:parent;anchors.margins:14;columns:win.width<780?1:2;rowSpacing:8;columnSpacing:10
                    ColumnLayout {
                        Layout.fillWidth:true;spacing:3
                        Text{Layout.fillWidth:true;text:win.heading(win.v.page);font.pixelSize:win.width<780?22:27;font.bold:true;color:win.ink;elide:Text.ElideRight}
                        Muted{Layout.fillWidth:true;text:win.v.page==="visual"?win.t("Sessão supervisionada · Autorização explícita","Supervised session · Explicit authorization"):win.t("Pesquisa local · Evidência verificável","Local research · Verifiable evidence");font.pixelSize:12}
                    }
                    RowLayout {
                        Layout.alignment:Qt.AlignLeft;spacing:6
                        Btn{text:"PT";selected:win.v.language==="pt";onClicked:controller.language("pt");implicitHeight:36;padding:8}
                        Btn{text:"EN";selected:win.v.language==="en";onClicked:controller.language("en");implicitHeight:36;padding:8}
                        Btn{text:win.dark?win.t("☀ Claro","☀ Light"):win.t("☾ Escuro","☾ Dark");onClicked:controller.theme(win.dark?"light":"dark");implicitHeight:36;padding:8}
                        Btn{
                            visible:win.v.page==="search"||win.v.page==="ask"||win.v.page==="visual";text:win.t("Exportar","Export");enabled:!controller.busy&&(win.v.page==="search"?win.v.results.length>0:win.v.page==="visual"?win.v.visual.rows.length>0:!!win.v.answer.intent)
                            implicitHeight:36;padding:8;onClicked:reportMenu.open()
                            Menu{id:reportMenu;MenuItem{text:"Word (.docx)";onTriggered:controller.export("docx")}MenuItem{text:"PDF (.pdf)";onTriggered:controller.export("pdf")}}
                        }
                    }
                }
            }
            Rectangle {
                visible:win.v.demo;Layout.fillWidth:true;Layout.preferredHeight:40;color:win.dark?"#273a48":"#e2f5f0"
                RowLayout{anchors.fill:parent;anchors.margins:4;Text{Layout.fillWidth:true;Layout.leftMargin:12;text:win.t("MODO DEMONSTRAÇÃO · dados sintéticos isolados","DEMO MODE · isolated synthetic data");color:win.teal;font.bold:true;font.pixelSize:12;elide:Text.ElideRight}Btn{text:win.t("Sair da demo","Exit demo");implicitHeight:30;padding:5;onClicked:controller.demo_stop()}}
            }
            Rectangle {
                visible:win.v.page!=="visual"
                Layout.fillWidth:true;Layout.preferredHeight:58;color:win.bg
                RowLayout{
                    anchors.fill:parent;anchors.leftMargin:20;anchors.rightMargin:20;spacing:8
                    Text{text:win.t("Âmbito:","Scope:");color:win.muted;font.pixelSize:14;font.bold:true}
                    Choice {
                        id:scope;objectName:"scopeSelector";model:win.scopeModel();textRole:"title";currentIndex:win.selectedIndex();Layout.fillWidth:true
                        onActivated:controller.select_chat(model[currentIndex].id);enabled:!controller.busy
                    }
                    Btn{text:win.t("+ Importar","+ Import");primary:true;visible:!win.v.demo;onClicked:controller.set_page("import")}
                }
            }
            ScrollView {
                id: scroll;Layout.fillWidth:true;Layout.fillHeight:true;clip:true;ScrollBar.horizontal.policy:ScrollBar.AlwaysOff
                ColumnLayout {
                    width:scroll.availableWidth;spacing:0
                    Loader { id:pageLoader; onLoaded: { if(scroll.contentItem) scroll.contentItem.contentY = 0 }
                        Layout.fillWidth:true; Layout.margins:20; sourceComponent: win.v.page==="home"?homePage:win.v.page==="archive"?archivePage:win.v.page==="search"?searchPage:win.v.page==="ask"?askPage:win.v.page==="import"?importPage:win.v.page==="visual"?visualPage:win.v.page==="settings"?settingsPage:aboutPage }
                }
            }
            Rectangle {
                Layout.fillWidth:true;Layout.preferredHeight:win.v.error?63:36;color:win.surface;border.color:win.line
                RowLayout{anchors.fill:parent;anchors.margins:8;spacing:8
                    BusyIndicator{running:controller.busy;visible:running;Layout.preferredWidth:25;Layout.preferredHeight:25}
                    Text{Layout.fillWidth:true; text:win.v.error||win.v.status;color:win.v.error?(win.dark?"#ffaaa9":"#bd3d43"):win.teal;font.pixelSize:12;wrapMode:Text.WrapAnywhere;textFormat:Text.PlainText}
                    Muted{visible:win.width>800;text:win.t("●  Dados no dispositivo","●  Data on device");font.pixelSize:11}
                }
            }
        }
    }
    Component {
        id:homePage
        ColumnLayout {
            spacing:16
            Rectangle {
                Layout.fillWidth:true;implicitHeight:hero.implicitHeight+42;radius:19
                gradient:Gradient{orientation:Gradient.Horizontal;GradientStop{position:0;color:"#11294c"}GradientStop{position:1;color:win.dark?"#143c66":"#164dbf"}}
                Image {
                    id: archiveArt
                    visible: parent.width >= 660
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    width: Math.min(286,parent.width*.30)
                    height: parent.height - 8
                    fillMode: Image.PreserveAspectFit
                    source: win.t("archive-pt.webp","archive-en.webp")
                    mipmap: true
                }
                ColumnLayout{id:hero;anchors.left:parent.left;anchors.right:parent.right;anchors.top:parent.top;anchors.margins:21;anchors.rightMargin:archiveArt.visible?archiveArt.width+12:21;spacing:9
                    Text{Layout.fillWidth:true;text:win.t("Encontre a mensagem. Preserve o contexto.","Find the message. Keep the context.");font.family:"Georgia";color:"white";font.pixelSize:win.width<800?23:win.width<1150?28:34;font.bold:true;wrapMode:Text.Wrap}
                    Text{Layout.fillWidth:true;text:win.t("Pesquise conversas no seu computador e exporte as mensagens com a data, o autor e a fonte.","Search conversations on your computer and export messages with dates, authors and sources.");color:"#eef5ff";font.pixelSize:15;wrapMode:Text.Wrap}
                    Flow{Layout.fillWidth:true;spacing:8
                        Btn{text:win.t("Importar conversa","Import conversation");visible:!win.v.demo;onClicked:controller.set_page("import")}
                        Btn{objectName:"demoStart";text:win.t("Experimentar demonstração","Try demonstration");visible:!win.v.demo;onClicked:controller.demo_start()}
                        Btn{text:win.t("Agente Visual","Visual Agent");primary:true;onClicked:controller.set_page("visual")}
                    }
                }
            }
            GridLayout { Layout.fillWidth:true;columns:win.width<850?2:4;columnSpacing:10;rowSpacing:10
                Stat{Layout.fillWidth:true;title:win.t("Conversas","Chats");value:String(win.v.stats.chats||0);caption:win.t("No âmbito seleccionado","In current scope")}
                Stat{Layout.fillWidth:true;title:win.t("Mensagens","Records");value:String(win.v.stats.count||0);caption:win.t("Registos importados","Imported records")}
                Stat{Layout.fillWidth:true;title:win.t("Remetentes","Senders");value:String(win.v.stats.senders||0);caption:win.t("Identidades do arquivo","Archive identities")}
                Stat{Layout.fillWidth:true;title:win.t("Fontes","Sources");value:String(win.v.sourceCount||0);caption:win.t("Exportações registadas","Recorded exports")}
            }
            Panel{
                Layout.fillWidth:true
                Head{text:win.t("Actividade recente","Recent activity")}
                Muted{Layout.fillWidth:true;visible:!(win.v.recent&&win.v.recent.length);text:win.t("Ainda não tem mensagens. Importe uma exportação local ou explore o exemplo sintético.","No messages yet. Import a local export or explore the synthetic sample.")}
                Repeater{model:(win.v.recent||[]).slice(0,4);delegate:Msg{required property var modelData;Layout.fillWidth:true;row:modelData}}
            }
            Panel{
                Layout.fillWidth:true
                Head{text:win.t("Insights locais","Local insights")}
                Muted{Layout.fillWidth:true;text:win.t("Estatísticas do âmbito actual, calculadas só no dispositivo.","Statistics for the current scope, computed only on this device.")}
                Copy{Layout.fillWidth:true;visible:!!(win.v.insights&&win.v.insights.first);text:win.t("Primeiro / último (UTC): ","First / latest (UTC): ")+String((win.v.insights&&win.v.insights.first)||"").slice(0,19)+" / "+String((win.v.insights&&win.v.insights.latest)||"").slice(0,19)}
                Copy{Layout.fillWidth:true;visible:!!(win.v.insights&&win.v.insights.senders_top&&win.v.insights.senders_top.length);text:win.t("Remetentes mais activos: ","Most active senders: ")+((win.v.insights&&win.v.insights.senders_top)||[]).map(function(r){return r.sender+" ("+r.count+")"}).join(", ")}
                Repeater{model:(win.v.insights&&win.v.insights.days)||[];delegate:RowLayout{required property var modelData;Layout.fillWidth:true;Muted{text:modelData.day;Layout.preferredWidth:110}Rectangle{Layout.fillWidth:true;height:10;radius:5;color:win.panel;Rectangle{height:10;radius:5;width:Math.max(8,parent.width*Math.min(1,modelData.count/Math.max(1,(win.v.stats.count||1))));color:win.teal}}Muted{text:String(modelData.count);Layout.preferredWidth:36}}}
                Muted{Layout.fillWidth:true;visible:!(win.v.insights&&win.v.insights.count);text:win.t("Os insights aparecem depois da primeira importação.","Insights appear after the first import.")}
            }
        }
    }
    Component {
        id:archivePage
        ColumnLayout {
            spacing:12
            Panel{
                Layout.fillWidth:true
                Head{text:win.t("Conversas importadas","Imported conversations")}
                Muted{Layout.fillWidth:true;text:win.t("Selecção por plataforma e conversa. O arquivo não implica sincronização com aplicações externas.","Select by platform and conversation. Archive does not imply synchronization with external apps.")}
                Muted{Layout.fillWidth:true;visible:!win.v.chats.length;text:win.t("Sem conversas importadas.","No imported conversations.")}
                Repeater{model:win.v.chats;delegate:Rectangle{
                    required property var modelData;Layout.fillWidth:true;implicitHeight:70;radius:11;color:win.panel;border.color:win.line
                    RowLayout{anchors.fill:parent;anchors.margins:10;spacing:10
                        Rectangle{width:38;height:38;radius:12;color:Qt.rgba(win.teal.r,win.teal.g,win.teal.b,.15);Text{anchors.centerIn:parent;text:String(modelData.platform).slice(0,1);color:win.teal;font.bold:true;font.pixelSize:17}}
                        ColumnLayout{Layout.fillWidth:true;Copy{Layout.fillWidth:true;text:modelData.title;font.bold:true}Muted{Layout.fillWidth:true;text:modelData.platform+" · "+modelData.count+" "+win.t("registos","records")}}
                        Btn{text:win.t("Abrir","Open");onClicked:{controller.select_chat(modelData.id);controller.set_page("search")}}
                    }
                }}
            }
            Panel{Layout.fillWidth:true;Head{text:win.t("Proveniência","Provenance")}
                Muted{Layout.fillWidth:true;text:win.t("Cada exportação tem uma impressão SHA-256 e ligação às mensagens de origem.","Each export has a SHA-256 fingerprint and links to its source messages.")}
                Repeater{model:win.v.sources;delegate:ColumnLayout{required property var modelData;Layout.fillWidth:true;Copy{Layout.fillWidth:true;text:modelData.filename+" · "+modelData.platform;font.bold:true}Muted{Layout.fillWidth:true;text:modelData.digest+"\n"+modelData.imported_utc}}}
            }
        }
    }
    Component {
        id:searchPage
        ColumnLayout {
            property alias queryField: searchInput
            spacing:13
            Panel {
                Layout.fillWidth:true;Head{text:win.t("Filtrar mensagens","Filter messages")}
                Field{id:searchInput;onAccepted:searchAction.clicked();objectName:"searchInput";Layout.fillWidth:true;placeholderText:win.t("Ex.: relatório, prazo…","E.g. report, deadline…");text:win.v.searchText}
                GridLayout {
                    Layout.fillWidth:true;columns:win.width<850?1:3
                    Field{id:senderInput;Layout.fillWidth:true;placeholderText:win.t("Remetente exacto (opcional)","Exact sender (optional)");text:win.v.sender}
                    Field{id:startInput;Layout.fillWidth:true;placeholderText:win.t("Desde UTC AAAA-MM-DD","From UTC YYYY-MM-DD");text:win.v.start}
                    Field{id:endInput;Layout.fillWidth:true;placeholderText:win.t("Até UTC AAAA-MM-DD","To UTC YYYY-MM-DD");text:win.v.end}
                }
                GridLayout {
                    Layout.fillWidth:true;columns:win.width<850?1:2
                    Choice{id:platformFilter;Layout.fillWidth:true;model:["", "WhatsApp","Telegram","Slack","Teams"];displayText:currentIndex<=0?win.t("Todas as plataformas","All platforms"):currentText}
                    Choice{id:sortFilter;Layout.fillWidth:true;model:[win.t("Mais recentes primeiro","Newest first"),win.t("Mais antigas primeiro","Oldest first")]}
                }
                RowLayout{Layout.fillWidth:true;Btn{id:searchAction;objectName:"searchGo";primary:true;text:win.t("⌕  Pesquisar","⌕  Search");onClicked:controller.find_filtered(searchInput.text,senderInput.text,startInput.text,endInput.text,platformFilter.currentIndex<=0?"":platformFilter.currentText,sortFilter.currentIndex===1)}Btn{text:win.t("Limpar","Clear");onClicked:{searchInput.text=senderInput.text=startInput.text=endInput.text="";platformFilter.currentIndex=0;sortFilter.currentIndex=0;controller.find_filtered("","","","","",false)}}Item{Layout.fillWidth:true}}
                Muted{Layout.fillWidth:true;text:win.t("Atalhos: Ctrl+F pesquisa · Ctrl+1–5 páginas · Ctrl+D tema · Ctrl+L idioma","Shortcuts: Ctrl+F search · Ctrl+1–5 pages · Ctrl+D theme · Ctrl+L language")}
            }
            Head{Layout.fillWidth:true;text:win.v.resultTotal+" "+(win.v.resultTotal===1?win.t("resultado","result"):win.t("resultados","results"))+" · "+win.v.results.length+" "+(win.v.results.length===1?win.t("exibido","shown"):win.t("exibidos","shown"))}
            Muted{Layout.fillWidth:true;visible:!win.v.results.length;text:win.v.searchText||win.v.sender||win.v.start||win.v.end||win.v.platform?win.t("Não foram encontradas mensagens nesse âmbito. Limpe os filtros ou alargue as datas.","No records found in this scope. Clear filters or widen the dates."):win.t("Ainda não há mensagens para pesquisar. Importe uma exportação ou abra a demonstração.","There are no messages to search yet. Import an export or open the demonstration.")}
            Repeater{model:win.v.results;delegate:Msg{required property var modelData;Layout.fillWidth:true;row:modelData}}
            Btn{visible:!!win.v.canLoadMore;text:win.t("Mostrar mais resultados","Show more results");onClicked:controller.load_more()}
        }
    }
    Component {
        id:askPage
        ColumnLayout {
            spacing:13
            Panel {
                Layout.fillWidth:true;Head{text:win.t("O que pretende saber?","What would you like to know?")}
                Muted{Layout.fillWidth:true;text:win.t("Respostas verificáveis a partir das regras locais: contagem, resumo estatístico, palavras entre aspas, tarefas, prazos e decisões candidatas.","Verifiable local rules: counts, statistical summaries, quoted phrases, candidate tasks, deadlines and decisions.")}
                Field{id:questionInput;objectName:"questionInput";Layout.fillWidth:true;placeholderText:win.t("Ex.: Quais são os prazos?","E.g. What are the deadlines?");text:win.v.question}
                GridLayout{Layout.fillWidth:true;columns:win.width<850?1:3
                    Field{id:askSender;Layout.fillWidth:true;placeholderText:win.t("Remetente exacto","Exact sender");text:win.v.sender}
                    Field{id:askStart;Layout.fillWidth:true;placeholderText:win.t("Desde UTC AAAA-MM-DD","From UTC YYYY-MM-DD");text:win.v.start}
                    Field{id:askEnd;Layout.fillWidth:true;placeholderText:win.t("Até UTC AAAA-MM-DD","To UTC YYYY-MM-DD");text:win.v.end}
                }
                Btn{objectName:"askGo";primary:true;text:win.t("Perguntar","Ask");enabled:questionInput.text.trim().length>0;onClicked:controller.ask(questionInput.text,askSender.text,askStart.text,askEnd.text)}
                Flow{Layout.fillWidth:true;spacing:7
                    Repeater{model:[win.t("Resumo","Summary"),win.t("Quantas mensagens?","How many messages?"),win.t("Prazos","Deadlines"),win.t("Decisões","Decisions")];delegate:Btn{required property var modelData;text:modelData;implicitHeight:34;padding:7;onClicked:{questionInput.text=modelData;controller.ask(questionInput.text,askSender.text,askStart.text,askEnd.text)}}}
                }
            }
            Panel{
                visible:!!win.v.answer.intent;Layout.fillWidth:true;stroke:win.accent
                Head{text:win.t("Resposta local","Local answer")}
                Copy{Layout.fillWidth:true;text:win.v.answer.answer||""}
                Muted{Layout.fillWidth:true;text:win.v.answer.notice||""}
            }
            Panel{
                visible:win.v.external&&!win.v.demo&&!!win.v.answer.intent;Layout.fillWidth:true
                Head{text:win.t("IA opcional — apenas excertos seleccionados","Optional AI — selected excerpts only")}
                Muted{Layout.fillWidth:true;text:win.t("Seleccione até 10 mensagens abaixo. A IA apenas sugere relevância, sem inventar uma resposta. O fornecedor pode cobrar.","Select up to 10 messages below. AI only suggests relevance without inventing an answer. The provider may charge.")}
                Btn{text:win.t("Rever dados a enviar","Preview data to send")+" ("+win.v.aiIds.length+")";enabled:win.v.aiIds.length>0&&win.v.providerStatus.configured;onClicked:controller.prepare_ai()}
                ColumnLayout{
                    visible:!!win.v.aiPreview.content;Layout.fillWidth:true
                    Muted{Layout.fillWidth:true;text:win.v.provider+" · "+win.v.model+" · "+win.t("Limite de saída: 500 tokens; tamanho de entrada estimado: ","Output limit: 500 tokens; estimated input size: ")+String(win.v.aiPreview.input_estimate_bytes||0)+" bytes"}
                    ScrollView{Layout.fillWidth:true;Layout.preferredHeight:180;TextArea{text:win.v.aiPreview.content||"";readOnly:true;wrapMode:TextEdit.WrapAnywhere;color:win.ink;font.pixelSize:12;background:Rectangle{radius:8;color:win.panel;border.color:win.line}}}
                    CheckBox{id:aiConsent;text:win.t("Autorizo o envio exacto destes dados e o eventual custo.","I authorize sending these exact data and any cost.");onVisibleChanged:checked=false}
                    Btn{primary:true;text:win.t("Enviar somente estes excertos","Send only these excerpts");enabled:aiConsent.checked&&!controller.busy;onClicked:{controller.run_ai(true);aiConsent.checked=false}}
                }
                Muted{visible:!!win.v.aiResult.notice;Layout.fillWidth:true;text:win.v.aiResult.notice||""}
                Repeater{model:win.v.aiResult.selected||[];delegate:Msg{required property var modelData;Layout.fillWidth:true;row:modelData}}
            }
            Head{visible:!!win.v.answer.intent;Layout.fillWidth:true;text:win.t("Evidências citadas","Cited evidence")+" · "+String(win.v.answer.evidence_count||0)}
            Repeater{model:win.v.answer.evidence||[];delegate:Msg{required property var modelData;Layout.fillWidth:true;row:modelData;selectable:win.v.external&&!win.v.demo;selected:win.v.aiIds.indexOf(modelData.id)>=0;onSelectionChanged:(id_,checked)=>controller.select_evidence(id_,checked)}}
        }
    }
    Component {
        id:importPage
        ColumnLayout {
            spacing:14
            Panel{
                Layout.fillWidth:true;Head{text:win.t("Importar exportação local","Import local export")}
                Muted{Layout.fillWidth:true;text:win.t("Escolha um ficheiro que tenha direito de copiar. A importação não abre a aplicação original e ignora os ficheiros de média.","Choose an export you are entitled to copy. Import does not open the original app and ignores media files.")}
                GridLayout{Layout.fillWidth:true;columns:win.width<850?1:2;rowSpacing:8
                    ColumnLayout{Layout.fillWidth:true;Muted{text:win.t("Plataforma","Platform")}Choice{id:platform;Layout.fillWidth:true;model:["WhatsApp","Telegram","Slack","Teams"]}}
                    ColumnLayout{Layout.fillWidth:true;Muted{text:win.t("Nome da conversa (WhatsApp/Slack isolado)","Chat name (WhatsApp/single Slack)")}Field{id:chatTitle;Layout.fillWidth:true;placeholderText:win.t("Opcional","Optional")}}
                    ColumnLayout{Layout.fillWidth:true;Muted{text:win.t("Ordem da data (WhatsApp)","Date order (WhatsApp)")}Choice{id:order;Layout.fillWidth:true;model:["auto","DMY","MDY"]}}
                    ColumnLayout{Layout.fillWidth:true;Muted{text:win.t("Fuso de horas sem offset","Zone for times without offset")}Field{id:zoneField;Layout.fillWidth:true;text:"UTC";placeholderText:"Africa/Maputo / +02:00"}}
                }
                Muted{Layout.fillWidth:true;text:win.t("Datas ambíguas não são adivinhadas: seleccione DMY (dia/mês) ou MDY (mês/dia). O fuso escolhido aplica-se às horas sem UTC/offset.","Ambiguous dates are not guessed: select DMY (day/month) or MDY (month/day). Chosen zone applies to times without UTC/offset.")}
                Btn{objectName:"importGo";primary:true;text:win.t("Escolher exportação…","Choose export…");enabled:!win.v.demo&&!controller.busy;onClicked:controller.choose_import(platform.currentText,chatTitle.text,order.currentText,zoneField.text)}
            }
            Panel{Layout.fillWidth:true;Head{text:win.t("Formatos suportados","Supported formats")}
                Copy{Layout.fillWidth:true;text:"WhatsApp  ·  TXT / ZIP (1 TXT)\nTelegram  ·  JSON (Desktop export)\nSlack  ·  JSON / ZIP (channel date files)\nTeams  ·  CSV (chat,sender,timestamp,text,message_id)"}
                Muted{Layout.fillWidth:true;text:win.t("64 MB por ficheiro, 32 MB de texto expandido, 100.000 registos. O CSV de Teams é um formato manual; não é uma integração nativa.","64 MB per file, 32 MB expanded text, 100,000 records. Teams CSV is a manual format, not a native integration.")}
            }
            Panel{visible:!!win.v.importResult.filename;Layout.fillWidth:true;Head{text:win.t("Última importação","Last import")}
                Copy{Layout.fillWidth:true;text:win.v.importResult.filename||""}
                Copy{Layout.fillWidth:true;text:win.t("Importados: ","Imported: ")+String(win.v.importResult.imported||0)+win.t(" · Repetidos: "," · Duplicates: ")+String(win.v.importResult.duplicates||0)+win.t(" · Conflitos: "," · Conflicts: ")+String(win.v.importResult.conflicts||0)}
                Muted{Layout.fillWidth:true;text:win.t("Média ignorada: ","Media ignored: ")+String(win.v.importResult.ignoredMedia||0)+"\n"+(win.v.importResult.warnings||[]).join("\n")}
            }
        }
    }
    Component {
        id:visualPage
        ColumnLayout {
            spacing:12
            property bool inSession:win.v.visual.state!=="stopped"
            property bool running:win.v.visual.state==="active"
            property var tasks:["latest","phrase","decisions","deadlines","tasks"]
            function taskTitle(value){
                switch(value){case "latest":return win.t("Últimos registos","Latest records");case "phrase":return win.t("Procurar expressão","Find phrase");case "decisions":return win.t("Decisões candidatas","Candidate decisions");case "deadlines":return win.t("Prazos candidatos","Candidate deadlines");default:return win.t("Tarefas candidatas","Candidate tasks")}
            }
            id:visualRoot
            GridLayout{
                Layout.fillWidth:true;columns:win.width>=1180?2:1;columnSpacing:14;rowSpacing:12
                ColumnLayout{
                    Layout.fillWidth:true;Layout.preferredWidth:650;Layout.alignment:Qt.AlignTop;spacing:12
                    Panel{
                        Layout.fillWidth:true
                        RowLayout{Layout.fillWidth:true;Head{text:win.t("Comando","Command")}Choice{id:task;Layout.fillWidth:true;model:[visualRoot.taskTitle("latest"),visualRoot.taskTitle("phrase"),visualRoot.taskTitle("decisions"),visualRoot.taskTitle("deadlines"),visualRoot.taskTitle("tasks")];enabled:!visualRoot.inSession}}
                        Field{id:phrase;Layout.fillWidth:true;visible:task.currentIndex===1;enabled:!visualRoot.inSession;placeholderText:win.t("Expressão a procurar","Phrase to find")}
                        Muted{Layout.fillWidth:true;text:win.t("Cada passo exige a sua acção. Candidatos por palavras explícitas, não conclusões.","Each step requires your action. Keyword candidates, not conclusions.")}
                    }
                    Panel{
                        Layout.fillWidth:true;stroke:visualRoot.running?win.supervise:win.line
                        Head{text:win.t("◎  Âmbito da tarefa · confirmação","◎  Task scope · confirmation")}
                        Muted{Layout.fillWidth:true;text:win.t("Escolha o âmbito. Modo: apenas leitura, sem envios.","Choose the scope. Mode: read only, no sending.")}
                        GridLayout{
                            Layout.fillWidth:true;columns:2
                            ColumnLayout{Layout.fillWidth:true;Muted{text:win.t("Aplicação","Application")}Choice{id:adapter;Layout.fillWidth:true;model:[win.t("ChatLens · arquivo importado","ChatLens · imported archive"),win.t("WhatsApp Web · simulação sintética","WhatsApp Web · synthetic simulation")];enabled:!visualRoot.inSession}}
                            ColumnLayout{Layout.fillWidth:true;Muted{text:win.t("Conversa","Chat")}Choice{id:visualChat;Layout.fillWidth:true;model:adapter.currentIndex===0?win.scopeModel():[{id:-1,title:win.t("Equipa fictícia · demo","Fictional team · demo")}];textRole:"title";currentIndex:adapter.currentIndex===0?win.selectedIndex():0;enabled:!visualRoot.inSession&&adapter.currentIndex===0;onActivated:controller.select_chat(model[currentIndex].id)}}
                            Field{id:visualStartDate;Layout.fillWidth:true;placeholderText:win.t("Desde UTC AAAA-MM-DD","From UTC YYYY-MM-DD");enabled:!visualRoot.inSession}
                            Field{id:visualEndDate;Layout.fillWidth:true;placeholderText:win.t("Até UTC AAAA-MM-DD","To UTC YYYY-MM-DD");enabled:!visualRoot.inSession}
                        }
                        CheckBox{id:scopeConfirm;text:win.t("Autorizo esta sessão limitada ao âmbito acima.","I authorize this session within the scope above.");enabled:!visualRoot.inSession}
                        Btn{objectName:"visualBegin";primary:true;text:win.t("▶  Iniciar sessão supervisionada","▶  Start supervised session");enabled:scopeConfirm.checked&&!visualRoot.inSession&&(adapter.currentIndex===1||win.v.selectedChat>=0);onClicked:{controller.visual_start(adapter.currentIndex===0?"archive":"demo",visualRoot.tasks[task.currentIndex],phrase.text,visualStartDate.text,visualEndDate.text,true);scopeConfirm.checked=false}}
                    }
                    Panel{
                        Layout.fillWidth:true;stroke:visualRoot.running?win.supervise:win.line
                        Flow{
                            Layout.fillWidth:true;spacing:6
                            Rectangle{height:40;width:Math.min(parent.width,210);radius:8;color:"transparent";Text{anchors.centerIn:parent;text:visualRoot.running?win.t("●  Sessão supervisionada","●  Supervised session"):visualRoot.inSession?win.t("Ⅱ Pausada","Ⅱ Paused"):win.t("○  Sessão inactiva","○  Session idle");color:visualRoot.running?win.teal:win.muted;font.bold:true;font.pixelSize:13}}
                            Btn{objectName:"visualStep";text:win.t("Ler página","Read page");enabled:visualRoot.running&&win.v.visual.steps<win.v.visual.maxSteps;onClicked:controller.visual_step()}
                            Btn{primary:true;text:win.v.visual.state==="paused"?win.t("▶ Retomar","▶ Resume"):win.t("Ⅱ Pausar","Ⅱ Pause");enabled:visualRoot.inSession;onClicked:visualRoot.running?controller.visual_pause():controller.visual_resume()}
                            Btn{primary:true;accent:"#a33c49";primaryText:"white";text:win.t("■ Parar","■ Stop");enabled:visualRoot.inSession;onClicked:controller.visual_stop()}
                        }
                        Rectangle{
                            Layout.fillWidth:true;implicitHeight:350;radius:13;border.width:visualRoot.running?3:1;border.color:visualRoot.running?win.supervise:win.line;color:win.dark?"#1a202c":"#e4f0f4";clip:true
                            ColumnLayout{
                                anchors.fill:parent;anchors.margins:10;spacing:10
                                Rectangle{
                                    Layout.fillWidth:true;Layout.preferredHeight:47;radius:8;color:"#12315c"
                                    RowLayout{anchors.fill:parent;anchors.margins:10;Text{Layout.fillWidth:true;text:visualRoot.inSession?(win.v.visual.simulated?win.t("SIMULAÇÃO · WhatsApp Web","SIMULATION · WhatsApp Web"):"ChatLens · "+win.v.visual.chat):win.t("Área de revisão","Review viewport");font.pixelSize:14;font.bold:true;color:"white";elide:Text.ElideRight}Text{text:win.t("SÓ LEITURA","READ ONLY");color:"#a2ebe5";font.pixelSize:11;font.bold:true}}
                                }
                                ScrollView{
                                    id:visualScroll;Layout.fillWidth:true;Layout.fillHeight:true;clip:true;ScrollBar.horizontal.policy:ScrollBar.AlwaysOff
                                    ColumnLayout{
                                        width:visualScroll.availableWidth;spacing:8
                                        Muted{Layout.fillWidth:true;visible:!win.v.visual.rows.length;text:!visualRoot.inSession?win.t("Inicie uma sessão delimitada para abrir a área de leitura. Nenhuma aplicação é observada em segundo plano.","Start a scoped session to open the viewport. No app is monitored in the background."):win.v.visual.steps===0?win.t("Sessão autorizada. Prima o botão Ler página para o primeiro passo.","Session authorized. Press Read page for the first step."):win.t("Sem resultados nesta página.","No results on this page.")}
                                        Repeater{model:win.v.visual.rows;delegate:Msg{required property var modelData;row:modelData;Layout.fillWidth:true}}
                                    }
                                }
                            }
                        }
                        Muted{Layout.fillWidth:true;text:win.t("Pausa automática quando esta janela perde foco. O agente não envia mensagens nem altera o arquivo.","Automatically pauses if this window loses focus. The agent sends no messages and does not modify the archive.")}
                    }
                }
                ColumnLayout{
                    Layout.fillWidth:true;Layout.preferredWidth:300;Layout.alignment:Qt.AlignTop;spacing:12
                    Panel{
                        Layout.fillWidth:true;Head{text:win.t("Progresso da tarefa","Task progress")}
                        Repeater{
                            model:[
                                {done:visualRoot.inSession,title:win.t("Aplicação confirmada","App confirmed"),detail:visualRoot.inSession?(win.v.visual.simulated?"WhatsApp Web (demo)":"ChatLens archive"):win.t("A aguardar confirmação","Awaiting confirmation")},
                                {done:visualRoot.inSession,title:win.t("Conversa seleccionada","Chat selected"),detail:win.v.visual.chat||win.t("A aguardar âmbito","Awaiting scope")},
                                {done:win.v.visual.steps>0,title:win.t("Leitura manual","Manual read"),detail:win.t("Passos concluídos: ","Completed steps: ")+win.v.visual.steps+" / 5"},
                                {done:win.v.visual.steps>0,title:win.t("Resultados","Results"),detail:win.v.visual.rows.length+" "+win.t("registos nesta página","records on this page")}
                            ]
                            delegate:RowLayout{
                                required property var modelData;Layout.fillWidth:true;spacing:10
                                Rectangle{width:28;height:28;radius:14;color:modelData.done?win.teal:win.panel;border.color:modelData.done?win.teal:win.line
                                    Text{anchors.centerIn:parent;text:modelData.done?"✓":"○";color:modelData.done?"white":win.muted;font.bold:true;font.pixelSize:15}}
                                ColumnLayout{Layout.fillWidth:true;spacing:2;Copy{Layout.fillWidth:true;text:modelData.title;font.bold:true;font.pixelSize:14}Muted{Layout.fillWidth:true;text:modelData.detail}}
                            }
                        }
                    }
                    Panel{
                        Layout.fillWidth:true;Head{text:win.t("Evidências · pré-visualização","Evidence · preview")}
                        Muted{Layout.fillWidth:true;text:win.t("Citações da página lida. O texto integral está na área de revisão.","Quotes from the reviewed page. Full text is in the review viewport.")}
                        Muted{Layout.fillWidth:true;visible:!win.v.visual.rows.length;text:win.t("A aguardar resultados…","Awaiting results…")}
                        Repeater{
                            model:(win.v.visual.rows||[]).slice(0,3)
                            delegate:Rectangle{
                                required property var modelData;Layout.fillWidth:true;implicitHeight:quoteCol.implicitHeight+20;radius:9;color:win.panel;border.color:win.line
                                Rectangle{x:0;y:6;width:3;height:parent.height-12;radius:2;color:win.accent}
                                ColumnLayout{id:quoteCol;anchors.left:parent.left;anchors.right:parent.right;anchors.top:parent.top;anchors.margins:10;spacing:6
                                    Copy{Layout.fillWidth:true;text:"“"+modelData.body+"”";font.pixelSize:13;maximumLineCount:4;elide:Text.ElideRight}
                                    Muted{Layout.fillWidth:true;text:modelData.sender+" · "+modelData.raw_time+"\n"+(modelData.source||"")+" · "+(modelData.locator||"");font.pixelSize:11}
                                }
                            }
                        }
                        Btn{text:win.t("Exportar evidências desta página","Export evidence on this page");enabled:win.v.visual.rows.length>0;Layout.fillWidth:true;onClicked:reportMenu.open()}
                    }
                }
            }
            Panel{
                Layout.fillWidth:true;fill:win.panel
                Muted{Layout.fillWidth:true;text:win.t("◇  Mantém o controlo: o adaptador real abre somente dados do arquivo local. O WhatsApp Web é uma simulação sintética, sem acesso à aplicação ou à sua conta.","◇  You remain in control: the real adapter opens only local archive data. WhatsApp Web is a synthetic simulation, with no access to the app or your account.")}
            }
        }
    }
    Component {
        id:settingsPage
        ColumnLayout {
            spacing:14
            Panel{Layout.fillWidth:true;Head{text:win.t("Aparência e idioma","Appearance and language")}
                RowLayout{Layout.fillWidth:true;Btn{text:win.t("Tema claro","Light theme");selected:!win.dark;onClicked:controller.theme("light")}Btn{text:win.t("Tema escuro","Dark theme");selected:win.dark;onClicked:controller.theme("dark")}}
                RowLayout{Layout.fillWidth:true;Btn{text:"Português";selected:win.v.language==="pt";onClicked:controller.language("pt")}Btn{text:"English";selected:win.v.language==="en";onClicked:controller.language("en")}}
            }
            Panel{Layout.fillWidth:true;Head{text:win.t("Integrações de IA","AI integrations")}
                Muted{Layout.fillWidth:true;text:win.t("O arquivo funciona sem IA. As chaves são guardadas apenas no cofre nativo do sistema. Não há ligação a subscrições pessoais, nem OAuth não autorizado.","Archive works without AI. Keys stay only in the native system vault. No personal subscription linking or unauthorized OAuth.")}
                CheckBox{text:win.t("Permitir pedidos explícitos a fornecedores externos","Allow explicit external provider requests");checked:win.v.external;onClicked:controller.external(checked)}
                Choice{id:providerChoice;Layout.fillWidth:true;model:["OpenAI","Anthropic"];currentIndex:win.v.provider==="OpenAI"?0:1;onActivated:controller.provider(currentText)}
                Choice{id:modelChoice;Layout.fillWidth:true;model:win.v.models;currentIndex:win.v.models.indexOf(win.v.model);onActivated:controller.model(currentText)}
                Muted{Layout.fillWidth:true;text:!win.v.providerStatus.available?win.t("Cofre seguro indisponível neste sistema.","Secure vault unavailable on this platform."):win.v.providerStatus.configured?win.t("Chave guardada; ligação não verificada.","Key stored; connection not checked."):win.t("Sem chave configurada.","No key configured.")}
                Field{id:keyInput;Layout.fillWidth:true;placeholderText:win.t("Nova chave API","New API key");echoMode:TextInput.Password;enabled:win.v.providerStatus.available&&!win.v.demo}
                Flow{Layout.fillWidth:true;spacing:8
                    Btn{text:win.t("Guardar no cofre","Save to vault");primary:true;enabled:keyInput.text.length>0&&win.v.providerStatus.available&&!win.v.demo;onClicked:{let k=keyInput.text;keyInput.clear();controller.save_key(k)}}
                    Btn{text:win.t("Remover chave","Remove key");enabled:win.v.providerStatus.configured&&!win.v.demo;onClicked:controller.remove_key()}
                    Btn{text:win.t("Verificar metadados do modelo","Check model metadata");enabled:win.v.providerStatus.configured&&win.v.external&&!win.v.demo&&!controller.busy;onClicked:controller.check_provider()}
                }
            }
            Panel{Layout.fillWidth:true;Head{text:win.t("Privacidade local","Local privacy")}
                Copy{Layout.fillWidth:true;text:win.t("Não há sincronização, vigilância, controlo externo ou mensagens automáticas. O ficheiro SQLite reside no perfil local e não é cifrado pelo ChatLens. Proteja o seu dispositivo e exportações.","No sync, monitoring, external control or automated messages. The SQLite archive lives in the local profile and is not encrypted by ChatLens. Protect your device and exports.")}
            }
        }
    }
    Component {
        id:aboutPage
        ColumnLayout{spacing:14;Panel{Layout.fillWidth:true
            RowLayout{Layout.fillWidth:true;Image{source:"logo.svg";Layout.preferredWidth:68;Layout.preferredHeight:68}ColumnLayout{Head{text:"ChatLens 0.1.2"}Muted{text:win.t("DanielPro · Arquivo de evidências","DanielPro · Evidence archive")}}}
            Copy{Layout.fillWidth:true;text:win.t("O ChatLens é 100% Open Source (Licença MIT). Reúne importação local, pesquisa SQLite FTS5, perguntas determinísticas, relatórios PDF/Word e modo visual delimitado.","ChatLens is 100% Open Source (MIT License). It combines local import, SQLite FTS5 search, deterministic questions, PDF/Word reports and scoped visual mode.")}
            Flow {
                Layout.fillWidth: true
                spacing: 10
                Btn { text:win.t("♡  Apoiar o ChatLens","♡  Support ChatLens"); primary:true; onClicked:Qt.openUrlExternally("https://chatlens.danielpro.dev/#apoiar") }
                Btn { text:"GitHub ↗"; onClicked:Qt.openUrlExternally("https://github.com/danielcodemoz/chatlens") }
            }
            Muted{Layout.fillWidth:true;text:win.t("Não autentica a origem dos ficheiros nem confirma que o histórico é completo. Os resultados exigem revisão humana. O modo visual externo é somente uma demonstração sem acesso às aplicações reais.","Does not authenticate source files or confirm a complete history. Results require human review. External visual mode is only a demonstration with no real app access.")}
            Muted{Layout.fillWidth:true;text:win.t("Atalhos: Ctrl+F pesquisa, Ctrl+1 Início, Ctrl+2 Conversas, Ctrl+3 Evidências, Ctrl+4 Perguntar, Ctrl+5 Importar, Ctrl+D tema, Ctrl+L idioma.","Shortcuts: Ctrl+F search, Ctrl+1 Home, Ctrl+2 Conversations, Ctrl+3 Evidence, Ctrl+4 Ask, Ctrl+5 Import, Ctrl+D theme, Ctrl+L language.")}
        }}
    }
}
