import SwiftUI
import UIKit

/// The first screen: the list of tools. Tap one to open its page.
struct HomeView: View {
    private let tools = Tool.all

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 14) {
                    Text("選一個工具。選好條件會拿到一張小抄，再幫你打開訂票或訂位的網頁。")
                        .font(.body)
                        .foregroundColor(Palette.ink)
                        .fixedSize(horizontal: false, vertical: true)

                    if tools.isEmpty {
                        Text("找不到工具清單。請重新安裝這個 app。")
                            .foregroundColor(Palette.muted)
                    }

                    ForEach(tools) { tool in
                        NavigationLink(value: tool) {
                            ToolRow(tool: tool)
                        }
                        .buttonStyle(.plain)
                        .accessibilityIdentifier("tool-" + tool.folder)
                    }

                    Text("工具本身不用連網就能開。訂票、訂位的網頁會用 Safari 打開，最後的送出由你自己按。這個 app 不存姓名、電話和身分證字號。")
                        .font(.footnote)
                        .foregroundColor(Palette.muted)
                        .fixedSize(horizontal: false, vertical: true)
                        .padding(.top, 6)
                }
                .padding(16)
            }
            .background(Palette.paper.ignoresSafeArea())
            .navigationTitle("訂票訂位")
            .navigationDestination(for: Tool.self) { tool in
                ToolPage(tool: tool)
            }
        }
        .tint(Palette.clay)
        // The pages have one look, a light one. The home screen keeps to it.
        .preferredColorScheme(.light)
    }
}

/// One tool in the list: its icon, its name and one line about it.
private struct ToolRow: View {
    let tool: Tool

    var body: some View {
        HStack(spacing: 14) {
            ToolIcon(tool: tool)
            VStack(alignment: .leading, spacing: 4) {
                Text(tool.title)
                    .font(.title3.weight(.semibold))
                    .foregroundColor(Palette.ink)
                Text(tool.subtitle)
                    .font(.subheadline)
                    .foregroundColor(Palette.muted)
                    .multilineTextAlignment(.leading)
                    .fixedSize(horizontal: false, vertical: true)
            }
            Spacer(minLength: 8)
            Image(systemName: "chevron.right")
                .font(.body.weight(.semibold))
                .foregroundColor(Palette.clay)
                .accessibilityHidden(true)
        }
        .padding(16)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(Palette.card)
        .clipShape(RoundedRectangle(cornerRadius: 16, style: .continuous))
        .overlay(
            RoundedRectangle(cornerRadius: 16, style: .continuous)
                .stroke(Palette.sand, lineWidth: 2)
        )
        .contentShape(Rectangle())
    }
}

/// The icon of the tool's own page, read from the files inside the app.
private struct ToolIcon: View {
    let tool: Tool

    var body: some View {
        Group {
            if let file = tool.icon, let picture = UIImage(contentsOfFile: file.path) {
                Image(uiImage: picture)
                    .resizable()
                    .scaledToFit()
            } else {
                Palette.clay
            }
        }
        .frame(width: 56, height: 56)
        .clipShape(RoundedRectangle(cornerRadius: 13, style: .continuous))
        .accessibilityHidden(true)
    }
}
