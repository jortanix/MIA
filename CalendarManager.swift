import Foundation
import EventKit

final class CalendarManager {
    private let store = EKEventStore()

    func requestAccess(completion: @escaping (Bool) -> Void) {
        store.requestAccess(to: .event) { granted, _ in
            DispatchQueue.main.async {
                completion(granted)
            }
        }
    }

    func addEvent(from event: CalendarEvent) throws {
        let ekEvent = EKEvent(eventStore: store)
        ekEvent.title = event.title
        ekEvent.startDate = event.start
        ekEvent.endDate = event.end
        ekEvent.calendar = store.defaultCalendarForNewEvents
        try store.save(ekEvent, span: .thisEvent, commit: true)
    }
}
