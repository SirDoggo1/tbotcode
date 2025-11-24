from ultralytics import YOLO

device = 'cuda'

def main():
    model = YOLO("yolo11n.pt")

    model.info()

    results = model.train(
        data="data.yaml",  
        epochs=160,       
        device=device,
        patience=10
    )

if __name__ == '__main__':
    main()