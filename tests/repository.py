from model import Product


class ProductRepository:
    '''产品仓库类，负责管理产品数据的存储和访问'''

    def __init__(self, products: dict[int, Product]):
        self.products = products

    # 根据商品ID查询商品实例
    def get_by_id(self, product_id: int) -> Product | None:
        return self.products.get(product_id)

    # 保存商品实例
    def save(self, product: Product) -> None:
        self.products[product.id] = product