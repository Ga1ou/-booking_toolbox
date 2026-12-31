import SwiftUI

/// The app starts here: one window that shows the list of tools.
@main
struct BookingToolboxApp: App {
    var body: some Scene {
        WindowGroup {
            HomeView()
        }
    }
}
