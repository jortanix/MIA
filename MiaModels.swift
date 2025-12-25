import Foundation

struct CommandResponse: Decodable {
    let reply: String
    let calendarEvent: CalendarEvent?

    enum CodingKeys: String, CodingKey {
        case reply
        case calendarEvent = "calendar_event"
    }
}

struct CalendarEvent: Decodable {
    let title: String
    let start: Date
    let end: Date
}
