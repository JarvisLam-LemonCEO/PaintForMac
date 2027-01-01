import AppKit
import WebKit
import UniformTypeIdentifiers

final class PaintApp: NSObject, NSApplicationDelegate, WKScriptMessageHandler, WKUIDelegate, WKNavigationDelegate, NSWindowDelegate {
    var window: NSWindow!
    var web: WKWebView!
    var approvedQuit = false
    var quitCheckPending = false
    var recent: [URL] = []
    var lastSaved: URL?

    func applicationDidFinishLaunching(_ notification: Notification) {
        let config = WKWebViewConfiguration()
        config.userContentController.add(self, name: "paint")
        web = WKWebView(frame: .zero, configuration: config)
        web.uiDelegate = self
        web.navigationDelegate = self
        web.setValue(false, forKey: "drawsBackground")
        window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 1440, height: 900), styleMask: [.titled, .closable, .miniaturizable, .resizable], backing: .buffered, defer: false)
        // Let AppKit own the entire title bar (including its empty space).
        // A full-size WKWebView otherwise consumes some window-drag mouse events.
        window.title = "Untitled - Paint"
        window.titleVisibility = .visible
        window.titlebarAppearsTransparent = false
        window.backgroundColor = NSColor(white: 0.125, alpha: 1)
        window.appearance = NSAppearance(named: .darkAqua)
        window.isMovable = true
        // Only the native title bar moves the window; canvas and controls keep their events.
        window.isMovableByWindowBackground = false
        window.contentMinSize = NSSize(width: 780, height: 500)
        window.contentView = web
        window.delegate = self
        window.center()
        window.makeKeyAndOrderFront(nil)
        makeMenus()
        if let url = Bundle.main.resourceURL?.appendingPathComponent("Web/index.html") {
            web.loadFileURL(url, allowingReadAccessTo: url.deletingLastPathComponent())
        }
        NSApp.activate(ignoringOtherApps: true)
    }

    func makeMenus() {
        let root = NSMenu()
        let appItem = NSMenuItem(); root.addItem(appItem)
        let appMenu = NSMenu(title: "Paint"); appItem.submenu = appMenu
        add(appMenu, "About Paint", "about", "")
        appMenu.addItem(.separator())
        appMenu.addItem(withTitle: "Hide Paint", action: #selector(NSApplication.hide(_:)), keyEquivalent: "h")
        appMenu.addItem(withTitle: "Quit Paint", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q")
        let fileItem = NSMenuItem(); root.addItem(fileItem); let file = NSMenu(title: "File"); fileItem.submenu = file
        add(file, "New", "new", "n"); add(file, "Open…", "open", "o"); add(file, "Import to Canvas…", "import", ""); add(file, "Recent…", "recent", ""); file.addItem(.separator()); add(file, "Save", "save", "s"); add(file, "Save Project…", "project", "S"); add(file, "Print…", "print", "p")
        let editItem = NSMenuItem(); root.addItem(editItem); let edit = NSMenu(title: "Edit"); editItem.submenu = edit
        add(edit, "Undo", "undo", "z"); add(edit, "Redo", "redo", "Z"); edit.addItem(.separator())
        for (title, selector, key) in [("Cut", "cut:", "x"), ("Copy", "copy:", "c"), ("Paste", "paste:", "v"), ("Select All", "selectAll:", "a")] {
            let item = NSMenuItem(title: title, action: #selector(menuEdit(_:)), keyEquivalent: key); item.target = self; item.representedObject = selector; edit.addItem(item)
        }
        let viewItem = NSMenuItem(); root.addItem(viewItem); let view = NSMenu(title: "View"); viewItem.submenu = view
        add(view, "Fit to Window", "fit", "0"); add(view, "Actual Size", "actual", "1"); add(view, "Rulers", "rulers", "r"); add(view, "Gridlines", "grid", "g"); add(view, "Layers", "layers", ""); add(view, "Full Screen", "fullscreen", "")
        let winItem = NSMenuItem(); root.addItem(winItem); let win = NSMenu(title: "Window"); winItem.submenu = win
        win.addItem(withTitle: "Minimize", action: #selector(NSWindow.miniaturize(_:)), keyEquivalent: "m"); NSApp.windowsMenu = win
        NSApp.mainMenu = root
    }
    func add(_ menu: NSMenu, _ title: String, _ command: String, _ key: String) {
        let item = NSMenuItem(title: title, action: #selector(menuCommand(_:)), keyEquivalent: key); item.target = self; item.representedObject = command; menu.addItem(item)
    }
    @objc func menuCommand(_ sender: NSMenuItem) { if let command = sender.representedObject as? String { call("paintAction", [command]) } }
    @objc func menuEdit(_ sender: NSMenuItem) {
        guard let selector = sender.representedObject as? String else { return }
        web.evaluateJavaScript("document.activeElement.matches('textarea,input,select,[contenteditable=true]')") { value, _ in
            if value as? Bool == true { NSApp.sendAction(NSSelectorFromString(selector), to: self.web, from: sender) }
            else { self.call("paintAction", [selector == "selectAll:" ? "selectall" : String(selector.dropLast())]) }
        }
    }
    func call(_ function: String, _ args: [Any] = []) {
        guard let bytes = try? JSONSerialization.data(withJSONObject: args), let json = String(data: bytes, encoding: .utf8) else { return }
        web.evaluateJavaScript("window.\(function).apply(null, \(json))") { _, error in if let error = error { NSLog("Paint JavaScript: %@", error.localizedDescription) } }
    }
    func error(_ message: String) { call("paintError", [message]) }
    func decoded(_ string: String?) -> Data? {
        guard let string = string, let index = string.firstIndex(of: ",") else { return nil }
        return Data(base64Encoded: String(string[string.index(after: index)...]))
    }
    func png(_ data: Data) -> Data? {
        guard let image = NSImage(data: data), let tiff = image.tiffRepresentation, let rep = NSBitmapImageRep(data: tiff) else { return nil }
        return rep.representation(using: .png, properties: [:])
    }
    func dataURL(_ data: Data) -> String { "data:image/png;base64," + data.base64EncodedString() }
    func openURL(_ url: URL, mode: String) {
        do {
            let data = try Data(contentsOf: url)
            let payload: String
            if url.pathExtension.lowercased() == "paintproj" {
                guard mode == "open", let text = String(data: data, encoding: .utf8) else { error("Invalid Paint project."); return }; payload = text
            } else {
                guard let converted = png(data) else { error("Unsupported image format."); return }; payload = dataURL(converted)
            }
            if mode == "open" { recent.removeAll { $0 == url }; recent.insert(url, at: 0); recent = Array(recent.prefix(10)); lastSaved = url; NSDocumentController.shared.noteNewRecentDocumentURL(url) }
            call("paintOpen", [payload, url.lastPathComponent, mode, url.path])
        } catch { self.error(error.localizedDescription) }
    }
    func openPanel(_ mode: String) {
        let panel = NSOpenPanel(); panel.allowedContentTypes = mode == "open" ? [.image, UTType(filenameExtension: "paintproj") ?? .data] : [.image]; panel.allowsMultipleSelection = false; panel.canChooseDirectories = false
        panel.beginSheetModal(for: window) { result in if result == .OK, let url = panel.url { self.openURL(url, mode: mode) } }
    }
    func recentPanel() {
        let urls = recent.isEmpty ? NSDocumentController.shared.recentDocumentURLs : recent
        guard !urls.isEmpty else { error("No recent files."); return }
        let alert = NSAlert(); alert.messageText = "Open Recent"; alert.informativeText = "Choose a recently opened file. Unsaved changes will be discarded only after confirmation."
        let popup = NSPopUpButton(frame: NSRect(x: 0, y: 0, width: 320, height: 26)); popup.addItems(withTitles: urls.map { $0.lastPathComponent }); alert.accessoryView = popup; alert.addButton(withTitle: "Open"); alert.addButton(withTitle: "Cancel")
        if alert.runModal() == .alertFirstButtonReturn, popup.indexOfSelectedItem >= 0 { web.evaluateJavaScript("window.paintCanClose()") { value, _ in if value as? Bool == true || self.confirmDiscard() { self.openURL(urls[popup.indexOfSelectedItem], mode: "open") } } }
    }
    func write(_ data: Data, to url: URL) {
        do { try data.write(to: url, options: .atomic); lastSaved = url; NSDocumentController.shared.noteNewRecentDocumentURL(url); call("paintSaved", [url.lastPathComponent, url.path]) }
        catch { self.error(error.localizedDescription) }
    }
    func save(_ message: [String: Any]) {
        guard let source = message["data"] as? String, let name = message["name"] as? String else { return }
        let project = message["project"] as? Bool == true
        guard let data = project ? source.data(using: .utf8) : decoded(source) else { error("Could not encode image."); return }
        if let path = message["path"] as? String, let last = lastSaved, last.path == path { write(data, to: last); return }
        let panel = NSSavePanel(); panel.nameFieldStringValue = name; panel.canCreateDirectories = true
        if let ext = name.split(separator: ".").last, let type = UTType(filenameExtension: String(ext)) { panel.allowedContentTypes = [type] }
        panel.beginSheetModal(for: window) { result in if result == .OK, let url = panel.url { self.write(data, to: url) } }
    }
    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage) {
        guard message.frameInfo.isMainFrame, let m = message.body as? [String: Any], let action = m["action"] as? String else { return }
        switch action {
        case "title":
            if let title = m["title"] as? String {
                window.title = title
            }
        case "open": openPanel(m["mode"] as? String ?? "open")
        case "recent": recentPanel()
        case "save": save(m)
        case "copy": if let data = decoded(m["data"] as? String), let im = NSImage(data: data) { NSPasteboard.general.clearContents(); NSPasteboard.general.writeObjects([im]) }
        case "paste": if let images = NSPasteboard.general.readObjects(forClasses: [NSImage.self]) as? [NSImage], let im = images.first, let tiff = im.tiffRepresentation, let d = png(tiff) { call("paintPaste", [dataURL(d)]) } else { error("No image in clipboard.") }
        case "print": if let data = decoded(m["data"] as? String), let im = NSImage(data: data) { let info = NSPrintInfo.shared.copy() as! NSPrintInfo; let page = info.imageablePageBounds.size; let scale = min(page.width / im.size.width, page.height / im.size.height); let view = NSImageView(frame: NSRect(origin: .zero, size: NSSize(width: im.size.width * scale, height: im.size.height * scale))); view.image = im; view.imageScaling = .scaleProportionallyUpOrDown; NSPrintOperation(view: view, printInfo: info).run() }
        case "share": if let data = decoded(m["data"] as? String), let im = NSImage(data: data) { let picker = NSSharingServicePicker(items: [im]); picker.show(relativeTo: NSRect(x: 250, y: web.bounds.height - 65, width: 30, height: 30), of: web, preferredEdge: .minY) }
        case "wallpaper": if let data = decoded(m["data"] as? String) { do { let dir = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0].appendingPathComponent("Paint/Wallpapers"); try FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true); let url = dir.appendingPathComponent(UUID().uuidString + ".png"); try data.write(to: url); if let screen = window.screen ?? NSScreen.main { try NSWorkspace.shared.setDesktopImageURL(url, for: screen, options: [:]); call("paintError", ["Desktop background updated."]) } } catch { self.error(error.localizedDescription) } }
        case "fullscreen": window.toggleFullScreen(nil)
        case "quit": approvedQuit = true; NSApp.terminate(nil)
        default: break
        }
    }
    func confirmDiscard() -> Bool { let alert = NSAlert(); alert.messageText = "Discard unsaved changes?"; alert.informativeText = "Changes to your drawing will be lost."; alert.addButton(withTitle: "Discard"); alert.addButton(withTitle: "Cancel"); return alert.runModal() == .alertFirstButtonReturn }
    func windowShouldClose(_ sender: NSWindow) -> Bool { NSApp.terminate(nil); return false }
    func applicationShouldTerminate(_ sender: NSApplication) -> NSApplication.TerminateReply {
        if approvedQuit || web == nil { return .terminateNow }
        if quitCheckPending { return .terminateLater }; quitCheckPending = true
        web.evaluateJavaScript("window.paintCanClose()") { result, _ in self.quitCheckPending = false; let ok = (result as? Bool == true) || self.confirmDiscard(); self.approvedQuit = ok; sender.reply(toApplicationShouldTerminate: ok) }
        return .terminateLater
    }
    func webView(_ webView: WKWebView, runJavaScriptAlertPanelWithMessage message: String, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping () -> Void) { let a = NSAlert(); a.messageText = message; a.addButton(withTitle: "OK"); a.beginSheetModal(for: window) { _ in completionHandler() } }
    func webView(_ webView: WKWebView, runJavaScriptConfirmPanelWithMessage message: String, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (Bool) -> Void) { let a = NSAlert(); a.messageText = message; a.addButton(withTitle: "OK"); a.addButton(withTitle: "Cancel"); a.beginSheetModal(for: window) { r in completionHandler(r == .alertFirstButtonReturn) } }
    func webView(_ webView: WKWebView, runJavaScriptTextInputPanelWithPrompt prompt: String, defaultText: String?, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (String?) -> Void) { let a = NSAlert(); a.messageText = prompt; let input = NSTextField(frame: NSRect(x: 0, y: 0, width: 250, height: 24)); input.stringValue = defaultText ?? ""; a.accessoryView = input; a.addButton(withTitle: "OK"); a.addButton(withTitle: "Cancel"); a.beginSheetModal(for: window) { r in completionHandler(r == .alertFirstButtonReturn ? input.stringValue : nil) } }
    func webView(_ webView: WKWebView, decidePolicyFor navigationAction: WKNavigationAction, decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) { decisionHandler(navigationAction.request.url?.isFileURL == true ? .allow : .cancel) }
}
let app = NSApplication.shared
let delegate = PaintApp()
app.delegate = delegate
app.setActivationPolicy(.regular)
app.run()
