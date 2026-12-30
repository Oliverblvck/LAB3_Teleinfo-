
import asyncio
import cv2
import logging
from aiortc import VideoStreamTrack #permet de créer une piste vidéo personnalisée.
from aiortc import RTCPeerConnection #représente la connexion WebRTC.
from aiortc.contrib.signaling import TcpSocketSignaling #permet d'échanger les messages SDP entre le serveur et le client à travers une connexion TCP.
from aiortc.mediastreams import MediaStreamError #représente une erreur ou une interruption dans la réception des images de la webcam.
from av import VideoFrame #permet de convertir les images OpenCV en images compatibles avec WebRTC.



logging.basicConfig(level=logging.INFO)

#permet de récupèrer les images de la webcam et les préparer pour leur transmission au client à travers WebRTC.
class WebcamVideoStreamTrack(VideoStreamTrack):

    def __init__(self, camera_id=0): # 0 correspond généralement à la webcam principale.
        super().__init__() #Initialisation de la classe VideoStreamTrack.
        self.web_cam = cv2.VideoCapture(camera_id) #Ouverture de la webcam avec OpenCV.

        if not self.web_cam.isOpened(): #Vérifier si la webcam a été correctement ouverte.
            self.web_cam.release() #Libérer les ressources si l'ouverture échoue.
            raise RuntimeError("Impossible d'ouvrir la webcam.")
        print("Webcam ouverte avec succès.")

    async def recv(self):
        pts, time_base = await self.next_timestamp()  # infos temporelles de la prochaine image.
        ret, frame = self.web_cam.read() # Lire une image depuis la webcam.<

        if not ret:
            raise MediaStreamError
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB) # WebRTC utilise le format RGB.

        # Transformation de l'image NumPy en objet VideoFrame.
        video_frame = VideoFrame.from_ndarray(
            frame,
            format="rgb24"
        )
        
        video_frame.pts = pts
        video_frame.time_base = time_base # Associer les infos temporelles à l'image

        return video_frame  # Retourner l'image prête à être transmise au client

    def stop(self):
        if self.web_cam.isOpened(): # Vérifier si la webcam est encore ouverte
            self.web_cam.release() # Libération de la caméra
            print("Webcam libérée.")
        super().stop()

# Configuration et exécution du serveur WebRTC.
async def setup_and_run_server(server_ip, server_port, webcam_id):

    # Le serveur attendra une connexion du client sur cette adresse et ce port pour échanger les informations SDP.
    signaling = TcpSocketSignaling(server_ip, server_port)

    # Créer une nouvelle connexion WebRTC.
    pc = RTCPeerConnection()

    # Initialiser la variable video permettant de libérer correctement la webcam à la fin.
    video = None
    @pc.on("connectionstatechange")
    async def on_connectionstatechange():
        print("État WebRTC :", pc.connectionState)

    @pc.on("iceconnectionstatechange")
    async def on_iceconnectionstatechange():

        # ICE permet aux deux appareils de trouver un chemin pour échanger les données WebRTC.
        print("État ICE :", pc.iceConnectionState)

    @pc.on("icegatheringstatechange")
    async def on_icegatheringstatechange():

        # Afficher l'état de collecte des informations ICE.
        print("Collecte ICE :", pc.iceGatheringState)

    # INITIALISATION DE LA WEBCAM
    try:
       
        video = WebcamVideoStreamTrack(webcam_id) #Création d'une piste vidéo à partir de la webcam.
        pc.addTrack(video) # Ajout de la piste vidéo à la connexion WebRTC.
        print("Serveur en attente du client...")

    
        # Créer une offre SDP décrivant les paramètres de communication proposés par le serveur
        offer = await pc.createOffer()

        # Description locale préparant les informations ICE
        await pc.setLocalDescription(offer)

        # Envoie de l'offre SDP au client à travers TCP et attente de la connexion du client
        await signaling.send(pc.localDescription)

        print("Offre envoyée. En attente de la réponse...")

        # Attendre la réponse créée par le client.
        answer = await signaling.receive()

        # Définir la réponse comme description distante.
        await pc.setRemoteDescription(answer)

        print("Réponse reçue.")

        # DÉMARRAGE DU STREAMING
        print("Streaming vidéo en cours...")

        # Garder le serveur actif tant que la connexion n'est ni en échec ni fermée
        while pc.connectionState not in ("failed", "closed"):

            # Attendre une seconde avant de vérifier à nouveau
            await asyncio.sleep(1)

    finally:
        # Arrêter la piste vidéo et libérer la webcam
        if video is not None:
            video.stop()

        await pc.close() # Fermeture de la connexion WebRTC

        # Fermeture de la connexion de signalisation TCP
        try:
            await signaling.close()
        except Exception:
            pass

        print("Arrêt du serveur.")
        

# Configuration des paramètres et l'execution du serveur
async def main():

    # Adresse IP du serveur.
    ip_address = "127.0.0.1" # 127.0.0.1 signifie que le client et le serveur fonctionnent sur le même ordinateur.

    # Port TCP pour la signalisation.
    port = 9999

    # Identifiant du webcam.
    camera_id = 0

    # Lancement du serveur avec les paramètres définis.
    await setup_and_run_server(
        ip_address,
        port,
        camera_id
    )

if __name__ == "__main__":
    try:
        asyncio.run(main()) #Exécution du main de façon asynchrone

    # Permettre à l'utilisateur d'arrêter le serveur manuellement avec Ctrl + C.
    except KeyboardInterrupt: 
        print("Arrêt du serveur.")
