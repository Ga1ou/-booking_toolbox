import Foundation

/// One tool on the home screen. The list is in Tools.json; the pages are in Web/.
struct Tool: Decodable, Hashable, Identifiable {
    /// The folder inside Web/ that holds the tool's page.
    let folder: String
    /// The repository the page is made in. tools/sync_web.py copies it from there.
    let repository: String
    /// The name on the home screen.
    let title: String
    /// One line under the name: what the tool does.
    let subtitle: String

    var id: String { folder }

    /// The first file of the tool's page inside the app, or nil when the app was built without it.
    var page: URL? {
        Bundle.main.url(forResource: "index", withExtension: "html", subdirectory: "Web/" + folder)
    }

    /// The picture the page uses as its own icon.
    var icon: URL? {
        Bundle.main.url(forResource: "icon-180", withExtension: "png", subdirectory: "Web/" + folder)
    }

    /// Every tool, in the order of Tools.json.
    static let all: [Tool] = load(from: Bundle.main)

    /// Reads Tools.json from a bundle. An unreadable list gives no tools; the home screen then says so.
    static func load(from bundle: Bundle) -> [Tool] {
        guard let file = bundle.url(forResource: "Tools", withExtension: "json"),
              let data = try? Data(contentsOf: file),
              let tools = try? JSONDecoder().decode([Tool].self, from: data) else {
            return []
        }
        return tools
    }
}
