import SwiftUI
import UIKit
import WebKit

/// One tool, on its own screen: its page, shown from the files inside the app.
struct ToolPage: View {
    let tool: Tool

    var body: some View {
        ZStack {
            Palette.paper.ignoresSafeArea()
            if let page = tool.page {
                PageView(page: page)
            } else {
                Text("找不到這個工具的網頁。請重新安裝這個 app。")
                    .foregroundColor(Palette.muted)
                    .padding()
            }
        }
        .navigationTitle(tool.title)
        .navigationBarTitleDisplayMode(.inline)
    }
}

/// A web view that shows one page from the app's own files and sends every other link outside.
struct PageView: UIViewRepresentable {
    /// The page's index.html inside the app.
    let page: URL

    func makeCoordinator() -> Coordinator {
        Coordinator(folder: page.deletingLastPathComponent())
    }

    func makeUIView(context: Context) -> WKWebView {
        let view = WKWebView(frame: .zero, configuration: WKWebViewConfiguration())
        view.navigationDelegate = context.coordinator
        view.uiDelegate = context.coordinator
        // Show the page's own background while it loads, not a white flash.
        view.isOpaque = false
        view.backgroundColor = Palette.paperForUIKit
        view.scrollView.backgroundColor = Palette.paperForUIKit
        // The page may read its own folder and nothing else in the app.
        view.loadFileURL(page, allowingReadAccessTo: context.coordinator.folder)
        return view
    }

    func updateUIView(_ view: WKWebView, context: Context) {}

    /// Asked by the web view before it follows any link.
    @MainActor
    final class Coordinator: NSObject, WKNavigationDelegate, WKUIDelegate {
        /// The folder of the page being shown.
        let folder: URL

        init(folder: URL) {
            self.folder = folder
        }

        func webView(_ webView: WKWebView,
                     decidePolicyFor navigationAction: WKNavigationAction) async -> WKNavigationActionPolicy {
            guard let link = navigationAction.request.url else {
                return .cancel
            }
            switch LinkPolicy.decide(link, pages: folder) {
            case .showHere:
                return .allow
            case .openOutside:
                // Hand the address to the system and do not wait for it: Safari, Phone or LINE takes over.
                UIApplication.shared.open(link, options: [:], completionHandler: nil)
                return .cancel
            case .refuse:
                return .cancel
            }
        }

        /// A link that asks for a new window gets none: the method above has already sent it outside.
        func webView(_ webView: WKWebView,
                     createWebViewWith configuration: WKWebViewConfiguration,
                     for navigationAction: WKNavigationAction,
                     windowFeatures: WKWindowFeatures) -> WKWebView? {
            nil
        }
    }
}
