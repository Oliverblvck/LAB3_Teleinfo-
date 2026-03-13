import asyncio
import cv2
from aiortc import RTCPeerConnection
from aiortc.contrib.signaling import TcpSocketSignaling


class VideoReceiver:

    def __init__(self):
        self.track = None

    async def receive_track(self, track):

        self.track = track

        while True:
            frame = await track.recv()

            img = frame.to_ndarray(format="bgr24")

            cv2.imshow("Video Stream", img)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break


async def stream(connection, signaling, video_receiver):

    await signaling.connect()

    connection.addTransceiver("video", direction="recvonly")

    offer = await connection.createOffer()
    await connection.setLocalDescription(offer)

    await signaling.send(connection.localDescription)

    answer = await signaling.receive()

    await connection.setRemoteDescription(answer)

    @connection.on("track")
    def on_track(track):

        print("Flux vidéo reçu")

        asyncio.create_task(video_receiver.receive_track(track))


async def main():

    signaling = TcpSocketSignaling("127.0.0.1", 9999)

    connection = RTCPeerConnection()

    video_receiver = VideoReceiver()

    await stream(connection, signaling, video_receiver)

    while True:
        await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(main())