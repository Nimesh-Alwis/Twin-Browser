import QtQuick
import QtWebEngine

Item {
    id: space
    property var tabs: []
    property int current: 0
    readonly property var tab: tabs[current] || null
    readonly property var web: tab ? tab.item : null
    property bool muted: false
    property var saved: []
    property bool gaming: false

    WebEngineProfilePrototype { id: session }

    function add(address) {
        let page = pageFactory.createObject(space)
        tabs = tabs.concat([page])
        current = tabs.length - 1
        if (address) open(address)
        return page
    }
    function open(address) {
        if (!address) return
        tab.active = true
        tab.item.url = address
        tab.item.forceActiveFocus()
    }
    function remove(i) {
        if (i < 0 || i >= tabs.length) return
        const old = tabs[i]
        const next = tabs.slice()
        next.splice(i, 1)
        if (current > i || current === next.length) current = Math.max(0, current - 1)
        tabs = next
        old.destroy()
        if (!tabs.length) add()
    }
    function bookmark() {
        if (!web) return
        const url = web.url.toString()
        saved = saved.includes(url) ? saved.filter(s => s !== url) : saved.concat([url])
    }
    Component.onCompleted: add()
    Component {
        id: pageFactory
        Loader {
            id: page
            anchors.fill: parent
            active: false
            visible: space.tab === page
            readonly property string label: item ? item.title || item.url.toString() : "New tab"
            sourceComponent: WebEngineView {
                id: view
                profile: session.instance()
                audioMuted: space.muted
                settings.localContentCanAccessFileUrls: false
                settings.localContentCanAccessRemoteUrls: false
                onPermissionRequested: permission => permission.deny()
                onNewWindowRequested: request => {
                    if (!request.userInitiated) return
                    const fresh = space.add()
                    fresh.active = true
                    request.openIn(fresh.item)
                }
                // Only pause eligible background pages. Never discard a page or its forms.
                function adjustActivity() {
                    const pause = space.gaming && !visible && !recentlyAudible &&
                                  recommendedState !== WebEngineView.LifecycleState.Active
                    lifecycleState = pause ? WebEngineView.LifecycleState.Frozen
                                           : WebEngineView.LifecycleState.Active
                }
                onVisibleChanged: adjustActivity()
                onRecommendedStateChanged: adjustActivity()
                onRecentlyAudibleChanged: adjustActivity()
            }
        }
    }
}
