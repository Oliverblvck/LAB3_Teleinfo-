
import asyncio
import cv2
import logging
from aiortc import RTCPeerConnection #représente la connexion WebRTC.
from aiortc.contrib.signaling import TcpSocketSignaling #permet d'échanger les messages SDP entre le serveur et le client à travers une connexion TCP.
from aiortc.mediastreams import MediaStreamError #représente une erreur ou une interruption dans la réception des images de la webcam.


logging.basicConfig(level=logging.INFO)

# Responsable de la réception et de l'affichage des images vidéo envoyées par le serveur.
class VideoReceiver:

    async def receive_track(self, track, stop_event):
        print("Flux vidéo reçu.")

        try:
            # Continuer à recevoir les images tant que l'utilisateur n'a pas demandé l'arrêt du programme.
            while not stop_event.is_set():

                # Attendre la prochaine image envoyée par le serveur.
                frame = await track.recv()

                # Convertir l'image au format BGR utilisé par OpenCV.
                img = frame.to_ndarray(format="bgr24")

                # Afficher l'image dans une fenêtre
                cv2.imshow("Video Stream", img)

                # Vérifier si l'utilisateur appuie sur la touche Q.
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    print("Arrêt demandé par l'utilisateur.")
                    stop_event.set()
                    break

        except MediaStreamError:
            print("Le flux vidéo est terminé.")

        finally:
            # Signaler que la réception doit s'arrêter.
            stop_event.set()

            # Fermer les fenêtres OpenCV.
            cv2.destroyAllWindows()


# réalise les échanges de signalisation WebRTC
async def stream(connection, signaling, video_receiver, stop_event):

    # 1. GESTION DE LA PISTE VIDÉO
    @connection.on("track")
    def on_track(track):

        print("Nouvelle piste détectée :", track.kind)

        # Vérifier que la piste reçue est une piste vidéo.
        if track.kind == "video":

            # Démarrage de la réception des images dans une tâche indépendante afin de ne pas bloquer la signalisation.
            asyncio.create_task(
                video_receiver.receive_track(track, stop_event)
            )

    # 2. DIAGNOSTIC DE LA CONNEXION WEBRTC
    @connection.on("connectionstatechange")
    async def on_connectionstatechange():

        print("État WebRTC :", connection.connectionState)

        # Si la connexion échoue ou est fermée, arrêter le client
        if connection.connectionState in ("failed", "closed"):
            stop_event.set()

    # 3. DIAGNOSTIC ICE (mécanisme utilisé par WebRTC pour trouver un chemin permettant aux deux appareils de communiquer)
    @connection.on("iceconnectionstatechange")
    async def on_iceconnectionstatechange():

        print("État ICE :", connection.iceConnectionState)

    @connection.on("icegatheringstatechange")
    async def on_icegatheringstatechange():

        print("Collecte ICE :", connection.iceGatheringState)

    # 4. RÉCEPTION DE L'OFFRE DU SERVEUR
    offer = await signaling.receive() # Le client attend que le serveur lui transmette son offre SDP

    print("Offre reçue du serveur.")

    # Définir l'offre reçue comme description distante.
    await connection.setRemoteDescription(offer)

    print("Description distante définie.")

    # 5. CRÉATION DE LA RÉPONSE
    answer = await connection.createAnswer() # Creation d'une réponse SDP à partir de l'offre reçue

    # Définir cette réponse comme description locale.
    await connection.setLocalDescription(answer)

    print("Réponse SDP créée.")

    # 6. ENVOI DE LA RÉPONSE AU SERVEUR
    await signaling.send(connection.localDescription) # Transmission de la réponse SDP au serveur via TCP

    print("Réponse envoyée au serveur.")

# Initialisation des composants du client et lancement du processus de réception vidéo.

async def main():

    # Adresse IP du serveur.
    server_ip = "127.0.0.1" # 127.0.0.1 signifie que le serveur et le client fonctionnent sur le même ordinateur

    # Port TCP utilisé pour échanger les messages de signalisation
    server_port = 9999

    # Création de l'objet de signalisation TCP
    signaling = TcpSocketSignaling(server_ip, server_port)

    # Connexion WebRTC.
    connection = RTCPeerConnection()

    # Créer le gestionnaire responsable de l'affichage vidéo.
    video_receiver = VideoReceiver()

    # Evénement pour contrôler l'arrêt du programme.
    stop_event = asyncio.Event()

    try:
        # Lancer les étapes de signalisation (réception de l'offre, création de la réponse et envoi)
        await stream(
            connection,
            signaling,
            video_receiver,
            stop_event
        )

        print("En attente du flux vidéo...")

        # Garder le client actif jusqu'à l'événement d'arrêt
        await stop_event.wait()

    finally:

        # Fermeture de la connexion WebRTC
        await connection.close()

        # Fermeture la connexion TCP de signalisation
        try:
            await signaling.close()
        except Exception:
            pass

        # Fermer toutes les fenêtres OpenCV.
        cv2.destroyAllWindows()

        print("Client arrêté.")

if __name__ == "__main__":

    try:
        asyncio.run(main()) # Exécuter de la fonction main de manière asynchrone

    except KeyboardInterrupt:
        # Permettre un arrêt manuel avec Ctrl + C.
        print("Arrêt du client.")
