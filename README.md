# Transmission vidéo en temps réel avec WebRTC

## Description du projet

Ce projet consiste à développer une application de communication vidéo en temps réel utilisant WebRTC, Python et OpenCV.
L'application permet de capturer les images d'une webcam depuis un serveur, puis de transmettre le flux vidéo à un client à travers une connexion WebRTC.
La signalisation entre le serveur et le client est réalisée à l'aide d'une connexion TCP.

## Technologies utilisées
- Python 3.10
- WebRTC
- aiortc
- OpenCV
- PyAV
- NumPy
- TCP (signalisation)

## Structure du projet
LAB3_Teleinfo-/
│
├── serveur.py
├── client.py
├── requirements.txt
├── .gitignore
└── README.md

## Prérequis
- Python 3.10
- pip
- Une webcam fonctionnelle
- Windows ou un environnement compatible avec les bibliothèques utilisées

## Installation (Sous Windows PowerShell)
### 1. Cloner le dépôt
git clone https://github.com/Oliverblvck/LAB3_Teleinfo-.git
cd LAB3_Teleinfo-

### 2. Créer un environnement virtuel
py -3.10 -m venv .venv

### 3. Activer l'environnement virtuel
.\.venv\Scripts\Activate.ps1

### 4. Installer les dépendances
python -m pip install -r requirements.txt

## Exécution du projet
Le serveur et le client doivent être lancés dans deux terminaux (fenetres Powershell) distincts.

### 1. Démarrer le serveur (dans le premier terminal):
python serveur.py

Le serveur initialise la webcam, crée une offre SDP et attend la connexion du client.

### 2. Démarrer le client (dans le deuxième terminal) :
python client.py

Le client reçoit l'offre du serveur, crée une réponse SDP et établit la connexion WebRTC.
Lorsque la connexion est établie, le flux vidéo apparaît dans une fenêtre OpenCV.
Pour arrêter l'affichage vidéo, appuyer sur la touche **Q**.

## Fonctionnement de l'application
Le fonctionnement repose sur les étapes suivantes :

1. Le serveur ouvre la webcam.
2. Le serveur crée une connexion WebRTC et génère une offre SDP.
3. L'offre est envoyée au client via TCP.
4. Le client reçoit l'offre et génère une réponse SDP.
5. Le client transmet sa réponse au serveur.
6. ICE recherche un chemin de communication entre les deux parties.
7. DTLS sécurise la communication.
8. Le serveur transmet les images sous forme de paquets RTP.
9. Le client reçoit, décode et affiche les images avec OpenCV.

## Bibliothèques principales

| Bibliothèque | Rôle |
|---|---|
| aiortc | Gestion de la communication WebRTC |
| aioice | Gestion de la connectivité ICE |
| OpenCV | Capture et affichage vidéo |
| PyAV | Manipulation des images vidéo |
| NumPy | Traitement des données d'image |
| PyOpenSSL | Fonctions cryptographiques utilisées par aiortc |

## Important
La version `cryptography==50.0.2` est conservée dans `requirements.txt`, car elle fait partie de la configuration validée pour ce projet.

## Captures de démonstration

Les captures suivantes illustrent le démarrage du serveur, le démarrage du client ainsi que l'envoi et la réception du flux vidéo.

### Démarrage du serveur
![Démarrage du serveur](captures_demonstrations/demarrage_serveur.png)

### Démarrage du client
![Démarrage du client](captures_demonstrations/demarrage_client.png)

### Envoi et réception du flux vidéo
![Envoi et réception du flux vidéo](captures_demonstrations/envoi_et_reception_flux.png)

## Auteur
Messan Olivier ANIMAKA

Projet réalisé dans le cadre du laboratoire de téléinformatique (LAB3 UQAR-2026)
