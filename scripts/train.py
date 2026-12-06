from app.services.ml_service import train
if __name__ == '__main__': print(train('both')['best_model'])
