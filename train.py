from ultralytics import YOLO

device = 'cuda'
def main():
    model = YOLO("yolov8n.pt")

    model.info()

    results = model.train(data="data.yaml", epochs=125, device=device)

if __name__ == '__main__':
    main()