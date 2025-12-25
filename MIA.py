import pyttsx3
from MIA_DB import (
    init_db,
    add_task,
    list_tasks,
    complete_task,
    get_user_stats,
    skip_task,
)
from pomodoro import PomodoroManager


class MiaTexte:
    def __init__(self):
        # Base de données
        init_db()

        # Synthèse vocale
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 180)
        self.engine.setProperty('volume', 0.9)
        for v in self.engine.getProperty('voices'):
            if 'fr' in v.id.lower() or 'french' in v.id.lower():
                self.engine.setProperty('voice', v.id)
                break

        # Pomodoro
        self.pomodoro = PomodoroManager(
            callback_start=lambda mins: self.parler(
                f"Pomodoro démarré : {mins} minutes de focus, ne lâche rien."
            ),
            callback_end=lambda pts: self.parler(
                f"Bravo, Pomodoro terminé ! Tu gagnes {pts} points de focus."
            ),
        )

    def parler(self, message: str):
        print(f"Mia : {message}")
        self.engine.say(message)
        self.engine.runAndWait()

    def boucle(self):
        self.parler("Bonjour Laura, je suis Mia en mode texte.")
        self.parler(
            "Commandes disponibles : 'bonjour mia', 'ajoute tâche', 'liste tâches', "
            "'valide tâche', 'évite tâche', 'points', 'démarre pomodoro', 'annule pomodoro', 'statut pomodoro', 'au revoir'."
        )

        while True:
            texte = input("Toi : ").strip().lower()
            if not texte:
                continue

            # Salutation
            if "bonjour mia" in texte:
                self.parler("Bonjour ! Prête à t’aider pour tes tâches et ta concentration.")

            # Ajout de tâche
            elif "ajoute tâche" in texte or "ajouter tâche" in texte:
                self.parler("D’accord, dis-moi la description de la tâche à ajouter.")
                desc = input("Nouvelle tâche : ").strip()
                if desc:
                    add_task(desc)
                    self.parler(f"La tâche « {desc} » a été ajoutée avec 10 points.")
                else:
                    self.parler("Je n’ai rien reçu, la tâche n’a pas été ajoutée.")

            # Liste des tâches
            elif "liste tâches" in texte or "lister tâches" in texte:
                tasks = list_tasks()
                if not tasks:
                    self.parler("Tu n’as encore aucune tâche enregistrée.")
                else:
                    self.parler("Voici tes dernières tâches :")
                    for tid, desc, due, status, pts in tasks:
                        print(f"- [{status}] ({pts} pts) #{tid} : {desc}")

            # Valider une tâche (gagner des points)
            elif "valide tâche" in texte or "valider tâche" in texte:
                self.parler("Donne-moi l'identifiant de la tâche à valider.")
                tid_str = input("ID tâche : ").strip()
                if tid_str.isdigit():
                    ok = complete_task(int(tid_str))
                    if ok:
                        self.parler(f"La tâche #{tid_str} est marquée comme terminée, points ajoutés.")
                    else:
                        self.parler("Impossible de valider cette tâche, vérifie l’ID ou son statut.")
                else:
                    self.parler("Ce n’est pas un identifiant valide.")

            # Éviter une tâche (payer en points)
            elif "évite tâche" in texte or "evite tâche" in texte or "skip tâche" in texte:
                self.parler("Donne-moi l'identifiant de la tâche à éviter.")
                tid_str = input("ID tâche : ").strip()
                if not tid_str.isdigit():
                    self.parler("Ce n’est pas un identifiant valide.")
                    continue

                ok, info = skip_task(int(tid_str))
                if ok:
                    cost = info
                    self.parler(f"La tâche #{tid_str} a été marquée comme évitée, tu as dépensé {cost} points.")
                else:
                    if info == "not_found":
                        self.parler("Je ne trouve pas cette tâche, vérifie l’ID.")
                    elif info == "already_done":
                        self.parler("Cette tâche est déjà terminée ou déjà évitée.")
                    elif info == "not_enough_points":
                        self.parler("Tu n’as pas assez de points pour éviter cette tâche.")
                    else:
                        self.parler("Impossible d’éviter cette tâche pour le moment.")

            # Stats : points, niveau, streak
            elif "points" in texte or "score" in texte or "niveau" in texte:
                user = get_user_stats()
                if user:
                    name, total, streak = user
                    level = total // 100 + 1
                    self.parler(
                        f"{name}, tu as {total} points, niveau {level}, "
                        f"et un streak de {streak} jours actifs."
                    )
                else:
                    self.parler("Je n’ai pas encore de statistiques enregistrées.")

            # Pomodoro : démarrer
            elif "démarre pomodoro" in texte or "demarre pomodoro" in texte or "pomodoro" in texte:
                if self.pomodoro.is_running():
                    self.parler("Un Pomodoro est déjà en cours.")
                else:
                    ok = self.pomodoro.start_pomodoro()
                    if not ok:
                        self.parler("Je ne peux pas démarrer le Pomodoro pour le moment.")

            # Pomodoro : annuler
            elif "annule pomodoro" in texte or "stop pomodoro" in texte:
                ok = self.pomodoro.cancel_pomodoro()
                if ok:
                    self.parler("Le Pomodoro en cours a été annulé, pas de points cette fois.")
                else:
                    self.parler("Aucun Pomodoro n’est en cours pour l’instant.")

            # Pomodoro : statut
            elif "statut pomodoro" in texte or "status pomodoro" in texte:
                if self.pomodoro.is_running():
                    self.parler("Un Pomodoro est en cours, reste concentrée.")
                else:
                    self.parler("Aucun Pomodoro n’est actif pour le moment.")

            # Quitter
            elif "au revoir" in texte or "quit" in texte or "exit" in texte:
                self.parler("Au revoir Laura, à bientôt pour la suite de Mia.")
                break

            # Par défaut
            else:
                self.parler(
                    "Je n’ai pas compris. Essaie par exemple « bonjour mia », "
                    "« ajoute tâche », « liste tâches », « valide tâche », "
                    "« évite tâche », « points » ou « démarre pomodoro »."
                )


if __name__ == "__main__":
    MiaTexte().boucle()