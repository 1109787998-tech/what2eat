class Product:
    """产品类"""

    def __init__(self, id: int, name: str, stock: int):
        self.id = id
        self.name = name
        self.stock = stock

    # 增加库存
    def increase_stock(self, amount: int) -> None:
        self.stock += amount

    # 减少库存
    def decrease_stock(self, amount: int) -> None:
        self.stock -= amount