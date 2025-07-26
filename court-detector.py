import cv2
import numpy as np
from enum import Enum

MERGE_COLLINEAR = True
USE_MERGED_SERVICE_LINE = False
USE_MERGED = True
MERGE_THRESHOLD = 200


"""
Masterplan:

we either have to make a dedicated stop at a corner to localize, or we can do continuously. 

look towards like the corner or something and just findhomography

then we are good yipee

we expect the points in certian positiions so just correct 



"""



tennis_court_lines=[]

tennis_court_points = [
    (0, 0),
    (0, 1.37),
    # (0, 5.485),
    (0, 9.6),
    (0, 10.97),
    (5.48, 0),
    (5.48, 1.37),
    (5.48, 5.485),
    (5.48, 9.6),
    (5.48, 10.97),
    (18.29, 0),
    (18.29, 1.37),
    (18.29, 5.485),
    (18.29, 9.6),
    (18.29, 10.97),
    (23.77, 0),
    (23.77, 1.37),
    # (23.77, 5.485),
    (23.77, 9.6),
    (23.77, 10.97)
]

if USE_MERGED:
    tennis_court_lines = [
    #doubles sidelines
    ((0, 0), (23.77, 0)),
    ((0, 10.97), (23.77, 10.97)),
    #baselines
    ((0, 0), (0, 10.97)),
    ((23.77, 0), (23.77, 10.97)),
    #singles sidelines
    ((0, 1.37), (23.77, 1.37)),
    ((0, 9.6), (23.77, 9.6)),
    #service lines
    ((5.48, 0), (5.48, 10.97)),
    ((18.29, 0), (18.29, 10.97)),
    #center service line
    ((0, 5.485), (23.77, 5.485))]

elif USE_MERGED_SERVICE_LINE:
    tennis_court_lines = [
    #doubles sidelines
    ((0, 0), (23.77, 0)),
    ((0, 10.97), (23.77, 10.97)),
    #baselines
    ((0, 0), (0, 10.97)),
    ((23.77, 0), (23.77, 10.97)),
    #singles sidelines
    ((0, 1.37), (23.77, 1.37)),
    ((0, 9.6), (23.77, 9.6)),
    #service lines
    ((5.48, 0), (5.48, 10.97)),
    ((18.29, 0), (18.29, 10.97)),
    #center service line
    ((5.48, 5.485), (18.29, 5.485)),

  ]

else:

  tennis_court_lines = [
      #doubles sidelines
      ((0, 0), (23.77, 0)),
      ((0, 10.97), (23.77, 10.97)),
      #baselines
      ((0, 0), (0, 10.97)),
      ((23.77, 0), (23.77, 10.97)),
      #singles sidelines
      ((0, 1.37), (23.77, 1.37)),
      ((0, 9.6), (23.77, 9.6)),
      #service lines
      ((5.48, 1.37), (5.48, 9.6)),
      ((18.29, 1.37), (18.29, 9.6)),
      #center service line
      ((5.48, 5.485), (18.29, 5.485)),

  ]


class Line: 
  x1,y1,x2,y2,theta = 0,0,0,0,0

  temp_x1, temp_y1, temp_x2, temp_y2 = 0, 0, 0, 0

  def __init__(self, x1, y1, x2, y2):
    self._set_new_coordinates(x1, y1, x2, y2)

  def _set_new_coordinates(self, x1, y1, x2, y2):
    self.x1 = x1
    self.y1 = y1
    self.x2 = x2
    self.y2 = y2
    self.temp_x1 = x1
    self.temp_y1 = y1
    self.temp_x2 = x2
    self.temp_y2 = y2
    self.theta = self._get_line_angle()

  def _get_line_angle(self) -> float:
    if self.x2 - self.x1 == 0:
        return 90 
    angle = np.arctan2(self.y2 - self.y1, self.x2 - self.x1) * 180 / np.pi
    if angle < 0:
        angle += 360
    return angle
  
  def bidirectional_extend(self, modifier=2, length=None) -> None:

      dx = self.x2 - self.x1
      dy = self.y2 - self.y1
      norm = np.hypot(dx, dy)

      length1 = (2000 - self.y1) / modifier if length is None else length
      length2 = (2000 - self.y2) / modifier if length is None else length

      # print(length1, length2)
      # set the new temporary coordinates
      self.temp_x1 = self.x1 - dx / norm * length1
      self.temp_y1 = self.y1 - dy / norm * length1
      self.temp_x2 = self.x2 + dx / norm * length2
      self.temp_y2 = self.y2 + dy / norm * length2

def are_collinear(line1: Line, line2: Line, angle_thresh=0.8, dist_thresh=3) -> bool:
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

def line_intersection(l1, l2, temp=False):
    
    if temp:
      line1 = (l1.temp_x1, l1.temp_y1), (l1.temp_x2, l1.temp_y2)
      line2 = (l2.temp_x1, l2.temp_y1), (l2.temp_x2, l2.temp_y2)
    else:
      line1 = (l1.x1, l1.y1), (l1.x2, l1.y2)
      line2 = (l2.x1, l2.y1), (l2.x2, l2.y2)

    xdiff = (line1[0][0] - line1[1][0], line2[0][0] - line2[1][0])
    ydiff = (line1[0][1] - line1[1][1], line2[0][1] - line2[1][1])

    def det(a, b):
        return a[0] * b[1] - a[1] * b[0]

    div = det(xdiff, ydiff)
    if div == 0:
       return None

    d = (det(*line1), det(*line2))
    x = det(d, xdiff) / div
    y = det(d, ydiff) / div

    if not (min(line1[0][0], line1[1][0]) <= x <= max(line1[0][0], line1[1][0]) and
            min(line1[0][1], line1[1][1]) <= y <= max(line1[0][1], line1[1][1]) and
            min(line2[0][0], line2[1][0]) <= x <= max(line2[0][0], line2[1][0]) and
            min(line2[0][1], line2[1][1]) <= y <= max(line2[0][1], line2[1][1])):
        return None
    return x, y

def cluster_points(points, threshold=5):
  clustered = []
  used = [False] * len(points)
  for i, pt in enumerate(points):
      if used[i]:
          continue
      cluster = [pt]
      used[i] = True
      for j in range(i + 1, len(points)):
          if used[j]:
              continue
          if np.hypot(pt[0] - points[j][0], pt[1] - points[j][1]) < threshold:
              cluster.append(points[j])
              used[j] = True
      # Average the cluster
      cluster = np.array(cluster)
      mean_pt = np.mean(cluster, axis=0)
      clustered.append(mean_pt)
  return np.array(clustered)

# cap = cv2.VideoCapture(0)  

while True:
    # ret, frame = cap.read()
    # if not ret:
    #     break

    #resize, grayscale, white threshold


    frame = cv2.imread(cv2.samples.findFile("court-test-manual/test-5.png"))
    # frame = cv2.imread(cv2.samples.findFile("court-test-manual/test.jpg"))



    frame = cv2.resize(frame, (1280, 960))
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)

    #skeletonize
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

    #find lines
    lines = cv2.HoughLinesP(thresh, 1, np.pi / 180, threshold=120, minLineLength=40, maxLineGap=10)

    #create lines array
    lines_array = []
    if lines is not None:
        for line in lines:
            l = Line(line[0][0], line[0][1], line[0][2], line[0][3])
            lines_array.append(l)

    #merge collinear lines
    if MERGE_COLLINEAR:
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

    # delete the center mark
    if lines_array:
        min_y = 10000
        idx_to_remove = -1
        for idx, l in enumerate(lines_array):
            highest_y = min(l.y1, l.y2)
            if highest_y < min_y:
                min_y = highest_y
                idx_to_remove = idx
        if idx_to_remove != -1:
            del lines_array[idx_to_remove]

    #attempt to extend lines
    for l in lines_array:
        if USE_MERGED:
            l.bidirectional_extend(length=MERGE_THRESHOLD)
        else:
          l.bidirectional_extend(modifier=20)

    #if a temporary line segment doesn't intersect with anything, revert it


    for l in lines_array:
      p1=False
      p2=False
      for l2 in lines_array:
          
          if l == l2:
              continue
          short1 = Line(l.temp_x1, l.temp_y1, l.x1, l.y1)
          short2 = Line(l.x2, l.y2, l.temp_x2, l.temp_y2)

          if line_intersection(short1, l2, True) is not None:
              p1 = True
          if line_intersection(short2, l2, True) is not None:
              p2= True
      if p1 is False:
          l.temp_x1 = l.x1
          l.temp_y1 = l.y1
      if p2 is False:
          l.temp_x2 = l.x2
          l.temp_y2 = l.y2
      

    #check for intersections
    perspective_points = []

    for l in lines_array:
        for l2 in lines_array:
            if l == l2:
                continue
            if l.temp_x1 == -1 or l.temp_y1 == -1 or l.temp_x2 == -1 or l.temp_y2 == -1:
                continue
            
            r = line_intersection(l, l2, True)
            if r is not None:
              perspective_points.append(r)
              
              # cv2.circle(frame, (int(r[0]), int(r[1])), 6, (255, 0, 0), -1)

            #   #find if the intersection point is within the bounds of a temporary line segment
              if (r[0] > min(l.temp_x1, l.x1) and r[0] < max(l.temp_x1, l.x1) and
                  r[1] > min(l.temp_y1, l.y1) and r[1] < max(l.temp_y1, l.y1)):
                  l.temp_x1 = r[0]
                  l.temp_y1 = r[1]
                  l.x1 = r[0]
                  l.y1 = r[1]
                  #check if r is in the temp segment of l2
                  if (r[0] > min(l2.temp_x1, l2.x1) and r[0] < max(l2.temp_x1, l2.x1) and
                      r[1] > min(l2.temp_y1, l2.y1) and r[1] < max(l2.temp_y1, l2.y1)):
                      l2.temp_x1 = r[0]
                      l2.temp_y1 = r[1]
                      l2.x1 = r[0]
                      l2.y1 = r[1]
                  if (r[0] > min(l2.temp_x2, l2.x2) and r[0] < max(l2.temp_x2, l2.x2) and
                      r[1] > min(l2.temp_y2, l2.y2) and r[1] < max(l2.temp_y2, l2.y2)):
                      l2.temp_x2 = r[0]
                      l2.temp_y2 = r[1]
                      l2.x2 = r[0]
                      l2.y2 = r[1]
              if (r[0] > min(l.temp_x2, l.x2) and r[0] < max(l.temp_x2, l.x2) and
                  r[1] > min(l.temp_y2, l.y2) and r[1] < max(l.temp_y2, l.y2)):
                  l.temp_x2 = r[0]
                  l.temp_y2 = r[1]
                  l.x2 = r[0]
                  l.y2 = r[1]
                  if (r[0] > min(l2.temp_x1, l2.x1) and r[0] < max(l2.temp_x1, l2.x1) and
                      r[1] > min(l2.temp_y1, l2.y1) and r[1] < max(l2.temp_y1, l2.y1)):
                      l2.temp_x1 = r[0]
                      l2.temp_y1 = r[1]
                      l2.x1 = r[0]
                      l2.y1 = r[1]
                  if (r[0] > min(l2.temp_x2, l2.x2) and r[0] < max(l2.temp_x2, l2.x2) and
                      r[1] > min(l2.temp_y2, l2.y2) and r[1] < max(l2.temp_y2, l2.y2)):
                      l2.temp_x2 = r[0]
                      l2.temp_y2 = r[1]
                      l2.x2 = r[0]
                      l2.y2 = r[1]

    perspective_points = np.array(perspective_points)
    perspective_points = cluster_points(perspective_points, threshold=10)









    #draw lines
    for l in lines_array:

      cv2.line(frame, (int(l.x1), int(l.y1)), (int(l.x2), int(l.y2)), (0, 0, 255), 2)




      
      
    i=1
    for pt in perspective_points:
        cv2.circle(frame, (int(pt[0]), int(pt[1])), 6, (255, 0, 0), -1)
        cv2.putText(frame, str(i), (int(pt[0]), int(pt[1])), cv2.FONT_HERSHEY_SIMPLEX, 2, (220,220,220), 2)
        i+=1
    #draw temporary lines
    # for l in lines_array:
    #     cv2.line(frame, (int(l.temp_x1), int(l.temp_y1)), (int(l.temp_x2), int(l.temp_y2)), (0, 255, 0), 1)
    frame = cv2.resize(frame, (1280//2, 960//2))

    cv2.imshow('white finder', frame)
    # break

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cv2.destroyAllWindows()