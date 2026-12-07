from repository import ProductRepository
from service import ProductService
from tests.model import Product

repository = ProductRepository({"8": Product(8, "电机", 50), "9": Product(9, "变频器", 20)})
service = ProductService(repository)
product = service.increase_stock(8, 100)
print(f"商品 {product.name} 的库存增加后为：{product.stock}")