import cv2


video = cv2.VideoCapture(0)

while True:
    ret , frame = video.read()
    frame = cv2.cvtColor(frame , cv2.COLOR_RGB2BGR)

    cv2.imshow("System Analysis", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break


video.release()
cv2.destroyAllWindows()