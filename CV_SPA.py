import cv2
from pupil_apriltags import Detector
import time

frame_size = [960, 720]
april_focal = [480, 360]

at_detector = Detector(
    families="tag36h11",
    nthreads=4,              # number of used thraets
    # controlling image downscaling(if 1.0 then nothing happens)
    quad_decimate=1.0,
    # how blure should the picture be(if 0.0 then nothing happens)
    quad_sigma=0.0,
    refine_edges=1,          # subpixle edge refinement
    decode_sharpening=0.8,   # helps if the picture is blury or at an angle
    debug=0,                 # if 0 debug output is off. If 1 diagnostic info will be back
)


def get_tags(img):
    tags = at_detector.detect(
        cv2.cvtColor(img, cv2.COLOR_BGR2GRAY),
        estimate_tag_pose=True,
        camera_params=(april_focal[0], april_focal[1], int(
            frame_size[0]/2), int(frame_size[1]/2)),
        tag_size=0.11
    )

    res = []
    if len(tags) > 0:
        for tag in tags:
            res.append([tag.tag_id, int(tag.center[0]), int(tag.center[1])])

    return res


vid0 = cv2.VideoCapture(0)
vid1 = cv2.VideoCapture(1)
vid2 = cv2.VideoCapture(2)

colorText = (0, 0, 153)
state = "None"
processList = ['charge', 'Mix', 'Asiab', 'Tint']
timeCounter = 0.0

idMix = 0
idAsiab = 0
idPackage = 0

timeMix = 0.0
timeAsiab = 0.0
timePackage = 0.0

t1 = 0.0
t2 = 0.0

while True:

    ret, frame0 = vid0.read()  # Mix
    copyFrame0 = frame0.copy()

    ret, frame1 = vid1.read()  # Asiab
    copyFrame1 = frame1.copy()

    ret, frame2 = vid2.read()  # Packaging
    copyFrame2 = frame2.copy()

    frame0 = cv2.cvtColor(frame0, cv2.COLOR_RGB2BGR)
    tags0 = get_tags(frame0)

    frame1 = cv2.cvtColor(frame1, cv2.COLOR_RGB2BGR)
    tags1 = get_tags(frame1)

    frame2 = cv2.cvtColor(frame2, cv2.COLOR_RGB2BGR)
    tags2 = get_tags(frame2)

    if len(tags0) > 0:
        for tag in tags0:
            if idMix != tag[0]:
                idMix = tag[0]
                timeMix = time.time()

            cv2.circle(copyFrame0, (tag[1], tag[2]), 50, (255, 255, 0), 5)

    if len(tags1) > 0:
        for tag in tags1:
            if idAsiab != tag[0]:
                idAsiab = tag[0]
                if idMix == idAsiab:
                    t1 = time.time() - timeMix
                    timeMix = 0.0
                    timeAsiab = time.time()

            cv2.circle(copyFrame1, (tag[1], tag[2]), 50, (255, 255, 0), 5)

    if len(tags2) > 0:
        for tag in tags2:
            if idPackage != tag[0]:
                idPackage = tag[0]
                if idAsiab == idPackage:
                    t2 = time.time() - timeAsiab
                    timeAsiab = 0.0

            cv2.circle(copyFrame0, (tag[1], tag[2]), 50, (255, 255, 0), 5)

    # if len(tags) > 0:
    #     for tag in tags:
    #         if 40 <= tag[0] < 50:
    #             state = processList[2]
    #             timeCounter = time.time()
    #             cv2.putText(copyFrame, f"TAG : {tag[0]}", (50, 80), cv2.FONT_HERSHEY_COMPLEX, 2.5, colorText, 3)
    #             cv2.circle(copyFrame, (tag[1], tag[2]), 50, (255, 255, 0), 5)
    #         elif 30 <= tag[0] < 40:
    #             state = processList[1]
    #             timeCounter = time.time()
    #             cv2.putText(copyFrame, f"TAG : {tag[0]}", (50, 80), cv2.FONT_HERSHEY_COMPLEX, 2.5, colorText, 3)
    #             cv2.circle(copyFrame, (tag[1], tag[2]), 50, (255, 255, 0), 5)

    # else:
    #     state = "None"
    #     cv2.putText(copyFrame, "Nothing", (50, 80), cv2.FONT_HERSHEY_COMPLEX, 2.5, colorText, 3)

    # timeState = time.time() - timeCounter
    # if timeCounter > 0 and timeState > 5.0:
    #     for i in range(15):
    #         print("Time State : ", timeState)
    #     timeCounter = 0.0

    # cv2.putText(copyFrame, state, (50, 150), cv2.FONT_HERSHEY_COMPLEX, 2.5, colorText, 3)

    cv2.putText(copyFrame0, f"Mix Time: {
                t1:.3f}", (50, 150), cv2.FONT_HERSHEY_COMPLEX, 1, colorText, 2)
    cv2.putText(copyFrame1, f"Asiab Time: {
                t2:.3f}", (50, 150), cv2.FONT_HERSHEY_COMPLEX, 2.5, colorText, 3)
    cv2.putText(copyFrame2, f"Package: {
                t1 + t2:.3f}", (50, 150), cv2.FONT_HERSHEY_COMPLEX, 2.0, colorText, 2)

    cv2.imshow("Frame 0 (MiX)", copyFrame0)
    cv2.imshow("Frame 1 (Asiab)", copyFrame1)
    cv2.imshow("Frame 2 (Package)", copyFrame2)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

vid0.release()
vid1.release()
cv2.destroyAllWindows()

