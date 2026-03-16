import asyncio
import cv2
from aiortc import RTCPeerConnection
from aiortc.contrib.signaling import TcpSocketSignaling


class VideoReceiver:

    def __init__(self):
        # variable qui contiendra le flux vidéo reçu
        self.track = None

    # fonction qui reçoit les images du serveur
    async def receive_track(self, track):

        # sauvegarde du flux vidéo
        self.track = track

        while True:
            # réception d'une image envoyée par le serveur
            frame = await track.recv()

            # conversion de l'image WebRTC vers un format OpenCV
            img = frame.to_ndarray(format="bgr24")

            # affichage de la vidéo dans une fenêtre
            cv2.imshow("Video Stream", img)


# fonction qui établit la connexion avec le serveur
async def stream(connection, signaling, video_receiver):

    await signaling.connect()

    # dire qu'on veut recevoir une vidéo
    connection.addTransceiver("video", direction="recvonly")

    # création d'une offre de connexion WebRTC
    offer = await connection.createOffer()
    await connection.setLocalDescription(offer)

    # envoi de l'offre au serveur
    await signaling.send(connection.localDescription)

    # réponse du serveur
    answer = await signaling.receive()

    await connection.setRemoteDescription(answer)

async def main():

    # création du système de communication TCP avec le serveur
    signaling = TcpSocketSignaling("127.0.0.1", 9999)

    # création de la connexion WebRTC
    connection = RTCPeerConnection()

    video_receiver = VideoReceiver()

    # lancement de la connexion et du streaming
    await stream(connection, signaling, video_receiver)

    # Pour garder le programme actif
    while True:
        await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(main())