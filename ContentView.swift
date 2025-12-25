import SwiftUI

struct ContentView: View {
    @StateObject private var vm = MiaViewModel()

    var body: some View {
        NavigationView {
            VStack(spacing: 16) {
                TextField("Commande pour Mia", text: $vm.inputText)
                    .textFieldStyle(RoundedBorderTextFieldStyle())
                    .padding(.horizontal)

                Button("Envoyer à Mia") {
                    Task {
                        await vm.sendCommand()
                    }
                }
                .buttonStyle(.borderedProminent)

                Text("Réponse de Mia :")
                    .font(.headline)
                Text(vm.replyText)
                    .padding()
                    .multilineTextAlignment(.leading)

                if !vm.lastEventInfo.isEmpty {
                    Text(vm.lastEventInfo)
                        .foregroundColor(.green)
                }

                Spacer()
            }
            .padding()
            .navigationTitle("Mia")
            .onAppear {
                vm.requestCalendarAccess()
            }
        }
    }
}
