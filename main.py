import os
import cv2
from cvzone.HandTrackingModule import HandDetector
import numpy as np

#variables
width,height=480,360
folderpath="templates"

# camera setup
cap=cv2.VideoCapture(0)
cap.set(3,width)
cap.set(4,height)

#get the images list
pathimages=sorted(os.listdir(folderpath),key=len)
print(pathimages)

#imageno to go back and forth
imageno=0
hs,ws=int(120*1.2),int(213*1.2)
threshold=280
buttonpressed=False
buttoncounter=0
buttondelay=20
prevX,prevY=0,0
annotations=[[]]
annotation_no=-1
annotationstart=False

# HandDetector
detector=HandDetector(detectionCon=0.8,maxHands=1)

while True:
    # import images
    success,img=cap.read()
    img=cv2.flip(img,1)
    pathfullimage=os.path.join(folderpath,pathimages[imageno])
    imgcurrent=cv2.imread(pathfullimage)
    imgcurrent = cv2.resize(imgcurrent, (1120, 680))  # or any size you prefer

    # adding webcam image on slide
    imgsmall=cv2.resize(img,(ws,hs))
    h,w,_=imgcurrent.shape
    webcamh,webcamw,_=img.shape
    imgcurrent[0:hs, abs(w-ws):w]=imgsmall

    hands,img=detector.findHands(img)
    cv2.line(img,(0,threshold),(width*10,threshold),(0,255,0),5)

    if hands and buttonpressed is False:
        hand=hands[0]
        fingers=detector.fingersUp(hand)
        cx,cy=hand["center"]
        lmList=hand['lmList'] 
        xval=int(np.interp(lmList[8][0],[webcamh//2,webcamw-50],[0,1220]))
        yval=int(np.interp(lmList[8][1],[80,webcamh-80],[0,690]))

        prevX = int((prevX * 0.8) + (xval * 0.2))               #for smoothing
        prevY = int((prevY * 0.8) + (yval * 0.2))
        indexfinger = (prevX, prevY)
        indexfinger1=(xval,yval)

        if(cy<=threshold):#if hand is the height of the face
            ##gesture 1
            if fingers==[1,0,0,0,0]:
                if imageno>0:
                    imageno-=1
                    buttonpressed=True
                    annotations=[[]]
                    annotation_no=-1
                    annotationstart=False

            ##gesture 2
            if fingers==[0,0,0,0,1]:
                if imageno<len(pathimages)-1:
                    imageno+=1
                    buttonpressed=True
                    annotations=[[]]
                    annotation_no=-1
                    annotationstart=False

            ##gesture 5
            if fingers==[0,1,1,1,0]:
                if annotations:
                    annotations.pop(-1)
                    annotation_no-=1
                    buttonpressed=True

            ##gesture 6
            if fingers==[0,1,1,1,1]:
                break


        ##gesture 3
        if fingers==[0,1,1,0,0]:
            cv2.circle(imgcurrent,indexfinger,12,(0,0,255),cv2.FILLED)
        ##gesture 4
        if fingers==[0,1,0,0,0]:
            if annotationstart is False:
                annotationstart=True
                annotation_no+=1
                annotations.append([])
            cv2.circle(imgcurrent,indexfinger1,12,(0,0,255),cv2.FILLED)
            annotations[annotation_no].append(indexfinger)
        else:
            if annotationstart:
                annotationstart=False

    for i in range(len(annotations)):
        for j in range (len(annotations[i])):
            if j!=0:
              cv2.line(imgcurrent,annotations[i][j-1],annotations[i][j],(0,0,200),12)    

    # buttonpressed iterations
    if(buttonpressed):
        buttoncounter+=1  
        if buttoncounter>buttondelay:
            buttonpressed=False
            buttoncounter=0

    cv2.imshow("slide",imgcurrent)
    cv2.imshow("image",img)
    key=cv2.waitKey(1)