import Foundation

/// Where a link may go when a page asks for it.
///
/// A page inside the app may show only the files in its own folder. A booking site or a phone
/// number opens outside the app, in Safari or the Phone app, where the person sees the address
/// and presses the last button themselves. Everything else is refused.
enum LinkPolicy {
    enum Decision: Equatable {
        /// A file of the page itself: show it in the app.
        case showHere
        /// A web address or a phone number: hand it to the system.
        case openOutside
        /// Anything else: do nothing.
        case refuse
    }

    /// - Parameters:
    ///   - link: what the page wants to open.
    ///   - pages: the folder of the page being shown.
    static func decide(_ link: URL, pages: URL) -> Decision {
        switch link.scheme?.lowercased() {
        case "file":
            return isInside(link, folder: pages) ? .showHere : .refuse
        case "https", "tel":
            return .openOutside
        default:
            return .refuse
        }
    }

    /// Whether a file is the folder itself or somewhere below it. "../" is worked out first.
    private static func isInside(_ file: URL, folder: URL) -> Bool {
        let wanted = plainPath(file)
        var allowed = plainPath(folder)
        if wanted == allowed {
            return true
        }
        if !allowed.hasSuffix("/") {
            allowed += "/"
        }
        return wanted.hasPrefix(allowed)
    }

    private static func plainPath(_ file: URL) -> String {
        file.standardizedFileURL.resolvingSymlinksInPath().path
    }
}
