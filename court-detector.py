import cv2
import numpy as np
from enum import Enum


class LineType(Enum):
    UNKNOWN = 0
    SIDELINE = 1
    BASELINE = 2
    SERVICE_LINE = 3
    CENTER_SERVICE_LINE = 4


class Line: 
  x1,y1,x2,y2,theta = 0,0,0,0,0

  def __init__(self, x1, y1, x2, y2):
    self._set_new_coordinates(x1, y1, x2, y2)

  def _set_new_coordinates(self, x1, y1, x2, y2):
    self.x1 = x1
    self.y1 = y1
    self.x2 = x2
    self.y2 = y2
    self.theta = self._get_line_angle()

  def _get_line_angle(self) -> float:
    if self.x2 - self.x1 == 0:
        return 90 
    angle = np.arctan2(self.y2 - self.y1, self.x2 - self.x1) * 180 / np.pi
    if angle < 0:
        angle += 360
    return angle

      
def are_collinear(line1: Line, line2: Line, angle_thresh=5, dist_thresh=20) -> bool:
    angle_diff = abs(line1.theta - line2.theta)
    angle_diff = min(angle_diff, 360 - angle_diff)
    if angle_diff > angle_thresh:
        return False

    def point_line_distance(px, py, x1, y1, x2, y2):
        norm = np.hypot(x2 - x1, y2 - y1)
        if norm == 0:
            return np.hypot(px - x1, py - y1)
        return abs((y2 - y1)*px - (x2 - x1)*py + x2*y1 - y2*x1) / norm

    d1 = point_line_distance(line2.x1, line2.y1, line1.x1, line1.y1, line1.x2, line1.y2)
    d2 = point_line_distance(line2.x2, line2.y2, line1.x1, line1.y1, line1.x2, line1.y2)
    if d1 < dist_thresh or d2 < dist_thresh:
        return True
    return False

# cap = cv2.VideoCapture(0)  

while True:
    # ret, frame = cap.read()
    # if not ret:
    #     break
    frame = cv2.imread(cv2.samples.findFile("test.jpg"))
    frame = cv2.resize(frame, (640, 480))

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    _, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)

    size = np.size(thresh)
    skel = np.zeros(thresh.shape, np.uint8)
    element = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
    done = False

    while not done:
        eroded = cv2.erode(thresh, element)
        temp = cv2.dilate(eroded, element)
        temp = cv2.subtract(thresh, temp)
        skel = cv2.bitwise_or(skel, temp)
        thresh = eroded.copy()
        zeros = size - cv2.countNonZero(thresh)
        if zeros == size:
            done = True

    thresh = skel


    lines = cv2.HoughLinesP(thresh, 1, np.pi / 180, threshold=135, 
                            minLineLength=50, maxLineGap=10)

    lines_array = []
    if lines is not None:
        for line in lines:
            l = Line(line[0][0], line[0][1], line[0][2], line[0][3])
            lines_array.append(l)



    merged_lines = []
    used = [False] * len(lines_array)

    for i in range(len(lines_array)):
        if used[i]:
            continue
        line1 = lines_array[i]
        points = [(line1.x1, line1.y1), (line1.x2, line1.y2)]
        for j in range(i + 1, len(lines_array)):
            if used[j]:
                continue
            line2 = lines_array[j]
            if are_collinear(line1, line2):
                
                used[j] = True

                points.append((line2.x1, line2.y1))
                points.append((line2.x2, line2.y2))

        max_dist = -1
        p1, p2 = points[0], points[1]
        for a in points:
            for b in points:
                dist = np.hypot(a[0] - b[0], a[1] - b[1])
                if dist > max_dist:
                    max_dist = dist
                    p1, p2 = a, b
                    # print(lines_array[i].theta, lines_array[j].theta, max_dist)
        merged = Line(p1[0], p1[1], p2[0], p2[1])
        merged_lines.append(merged)
        used[i] = True

    lines_array = merged_lines

    lines_array = [l for l in lines_array if np.hypot(l.x2 - l.x1, l.y2 - l.y1) >= 150]


    for l in lines_array:
        
      cv2.line(frame, (l.x1, l.y1), (l.x2, l.y2), (0, 0, 255), 2)

      cv2.circle(frame, (l.x1, l.y1), 6, (0, 255, 255), -1) 
      cv2.circle(frame, (l.x2, l.y2), 6, (0, 255, 255), -1)

      cv2.putText(frame, str(int(l.theta)), (int((l.x1 + l.x2) / 2) - 10, int((l.y1 + l.y2) / 2) - 15 + 7),
                  cv2.FONT_HERSHEY_SIMPLEX, 0.55, (240, 100, 0), 2)

    cv2.imshow('white finder', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cv2.destroyAllWindows()