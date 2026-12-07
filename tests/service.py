
from model import Product
from repository import ProductRepository


class ProductService:

    # 1. 编写初始化方法
    def __init__(self, repository: ProductRepository):
        self.repository = repository

    # 2. 定义增加库存的方法
    def increase_stock(self, product_id: int, amount: int): 
        product = self.repository.get_by_id(product_id)
        #增加库存
        product.increase_stock(amount)
        # 保存修改后的商品实例
        self.repository.save(product)
        return product