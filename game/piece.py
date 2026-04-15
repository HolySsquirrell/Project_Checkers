class Piece:
    def __init__(self, row, col, color):
        self.row = row
        self.col = col
        self.color = color  
        self.king = False
        
    def direction(self):
        if self.color == "RED":   
            return 1
        else:                         
            return -1