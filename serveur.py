import asyncio
import cv2
from aiortc import VideoStreamTrack, RTCPeerConnection
from aiortc.contrib.signaling import TcpSocketSignaling
from av import VideoFrame

class WebcamVideoStreamTrack(VideoStreamTrack):

    def __init__(self, camera_id):
        super().__init__()

        # ouverture de la webcam
        self.web_cam = cv2.VideoCapture(camera_id)

    # fonction pour capturer chaque image
    async def recv(self):
        pts, time_base = await self.next_timestamp()

        # capture d'une image de la webcam
        ret, frame = self.web_cam.read()
     
        # Au cas ou la webcam ne fonctionne pas
        if not ret:
            return None

        # conversion des couleurs et d'image
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        video_frame = VideoFrame.from_ndarray(frame, format="rgb24")
        
        # ajout des informations de synchronisation
        video_frame.pts = pts
        video_frame.time_base = time_base

        return video_frame

# fonction qui démarre le serveur
async def setup_and_run_server(server_ip, server_port, webcam_id):

    signaling = TcpSocketSignaling(server_ip, server_port)

    # création de la connexion WebRTC
    pc = RTCPeerConnection()

    # création du flux vidéo provenant de la webcam
    video = WebcamVideoStreamTrack(webcam_id)

    pc.addTrack(video)

    print("Serveur en attente du client...")

    # attendre l'offre du client
    offer = await signaling.receive()

    print("Client connecté")

    await pc.setRemoteDescription(offer)

    answer = await pc.createAnswer()
    await pc.setLocalDescription(answer)

     # envoi de la réponse au client
    await signaling.send(pc.localDescription)

    print("Streaming en cours...")

    # Pour garder le programme actif
    while True:
        await asyncio.sleep(1)


async def main():

    ip_address = "127.0.0.1"
    port = 9999
    camera_id = 0

    # lancement du serveur
    await setup_and_run_server(ip_address, port, camera_id)


if __name__ == "__main__":
    asyncio.run(main())