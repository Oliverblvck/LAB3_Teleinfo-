import asyncio
import cv2
from aiortc import VideoStreamTrack, RTCPeerConnection
from aiortc.contrib.signaling import TcpSocketSignaling
from av import VideoFrame

class WebcamVideoStreamTrack(VideoStreamTrack):

    def __init__(self, camera_id):
        super().__init__()
        self.cap = cv2.VideoCapture(camera_id)

    async def recv(self):
        pts, time_base = await self.next_timestamp()

        ret, frame = self.cap.read()

        if not ret:
            return None

        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        video_frame = VideoFrame.from_ndarray(frame, format="rgb24")
        video_frame.pts = pts
        video_frame.time_base = time_base

        return video_frame

async def setup_and_run_server(server_ip, server_port, webcam_id):

    signaling = TcpSocketSignaling(server_ip, server_port)
    connection = RTCPeerConnection()

    video = WebcamVideoStreamTrack(webcam_id)
    connection.addTrack(video)

    print("Serveur en attente du client...")

    # attendre l'offre du client
    offer = await signaling.receive()

    print("Client connecté")

    await connection.setRemoteDescription(offer)

    answer = await connection.createAnswer()
    await connection.setLocalDescription(answer)

    await signaling.send(connection.localDescription)

    print("Streaming en cours...")

    while True:
        await asyncio.sleep(1)

async def main():

    ip_address = "127.0.0.1"
    port = 9999
    camera_id = 0

    await setup_and_run_server(ip_address, port, camera_id)


# if __name__ == "__main__":
    asyncio.run(main())