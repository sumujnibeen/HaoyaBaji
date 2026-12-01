from processors.hand_processor import HandProcessor

class HandModule:
    def __init__(self):
        self.processor = HandProcessor()

    def process(self, landmarks):
        return self.processor.process(landmarks)
