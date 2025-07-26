from ultralytics import YOLO
import cv2
import numpy as np

#flags
DETECT_BALLS = True
DETECT_COURT = True

device='cuda'
threshold = 0.5

ball_storage = []

class ball:

    def __init__(self, coords: tuple): #x1, y1, x2, y2
        self.destructionCounter = 0
        self.modify_coords(coords)
        self._update()
    
    def _update(self):
        self.diameter = min(self.coords[2]-self.coords[0], self.coords[3]-self.coords[1])

    def modify_coords(self, coords):
        if not coords:
            self.destructionCounter += 1
        else:
            self.coords = coords[0], coords[1], coords[2], coords[3]
            self.destructionCounter = 0

        self._update()


def getDist(radius):
    #https://www.desmos.com/calculator/oo4c2ot8gd
    # return 2947.21791*(pow(radius, -1.04477))
    return 1269.89918*(pow(radius, -0.974779))


def main():

    cap = cv2.VideoCapture(0)
    model_path = "C:/Users/Jasper/Desktop/tbotcode/runs/detect/train14/weights/best.pt"
    model = YOLO(model_path)

    c=0

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if DETECT_BALLS:
          results = model(frame)[0]

          for result in results.boxes.data.tolist():
              x1, y1, x2, y2, score, class_id = result

              if score > threshold:

                  est_r = min(x2-x1, y2-y1)/2
      
                  cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 255), 1)
                  cv2.rectangle(frame, (int((x1+0.5*(x2-x1)) - est_r), int((y1+0.5*(y2-y1)) - est_r)), (int((x1+0.5*(x2-x1)) + est_r), int((y1+0.5*(y2-y1)) + est_r)), (255, 0, 0), 1)
                  cv2.putText(frame, f"{str(round(est_r*2, 1))}px, {str(round(getDist(est_r*2), 1))}in", (int(x1), int(y1 - 10)), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 1, cv2.LINE_AA)
                  c+=1


          cv2.putText(frame, str(c), (5, 20), 
                      cv2.FONT_HERSHEY_SIMPLEX, 0.7, ((0, 255, 0) if c else (0, 0, 255)), 2, cv2.LINE_AA)    
          
          c=0

        cv2.imshow('tennis bot r1', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


#try to convert the space where a ball is into some grayscale, find a circle and then calculate its dia




if __name__ == '__main__':
    main()


    #train
    # model = YOLO("yolov8n.pt")

    # model.info()

    # results = model.train(data="data.yaml", epochs=4, device=device)







#old circle code:
                # #round to int(yolo does weird float stuff)
                # x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                # #find roi
                # roi = frame[y1:y2, x1:x2]
                # roi_gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
                # roi_blur = cv2.GaussianBlur(roi_gray, (9, 9), 2)
                # #find the circles
                # circles = cv2.HoughCircles(roi_blur, cv2.HOUGH_GRADIENT, dp=1.2, minDist=30, param1=100, param2=25, maxRadius=int(min(x2-x1, y2-y1)/1.2))
                # c+=1
                
                # if circles is not None:
                #     # # round to int and find best circle
                #     # circles = np.round(circles[0, :]).astype("int")
                #     # best_circle = max(circles, key=lambda c: c[2])
                #     # xc, yc, rc = best_circle
                #     # # put the text on screen
                #     # cv2.circle(frame, (x1+xc, y1+yc), rc, (0, 255, 0), 4)
                #     circles = np.round(circles[0, :]).astype("int")
                #     for i in circles:
                #         cv2.circle(frame, (i[0]+x1, i[1]+y1), i[2], (0, 255, 0), 4)
                #         cv2.putText(frame, str(i[2]*2), (int(x1), int(y1 - 10)), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3, cv2.LINE_AA)