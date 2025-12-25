import Foundation

@MainActor
final class MiaViewModel: ObservableObject {
    @Published var inputText: String = ""
    @Published var replyText: String = ""
    @Published var lastEventInfo: String = ""

    private let calendarManager = CalendarManager()

    func requestCalendarAccess() {
        calendarManager.requestAccess { granted in
            if !granted {
                self.replyText = "Accès au calendrier refusé."
            }
        }
    }

    func sendCommand() async {
        guard let url = URL(string: "http://159.84.227.100:8000/command") else { return }

        let payload = ["text": inputText]
        guard let body = try? JSONSerialization.data(withJSONObject: payload) else { return }

        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = body

        do {
            let (data, _) = try await URLSession.shared.data(for: request)
            let decoder = JSONDecoder()
            decoder.dateDecodingStrategy = .iso8601
            let response = try decoder.decode(CommandResponse.self, from: data)

            replyText = response.reply

            if let ce = response.calendarEvent {
                do {
                    try calendarManager.addEvent(from: ce)
                    lastEventInfo = "Événement ajouté : \(ce.title)"
                } catch {
                    lastEventInfo = "Erreur ajout calendrier : \(error.localizedDescription)"
                }
            } else {
                lastEventInfo = ""
            }
        } catch {
            replyText = "Erreur réseau ou de décodage : \(error.localizedDescription)"
        }
    }
}
