from tools import query_weather, calculate_shipping, convert_usd_to_cny

print("=== 天气测试 ===")
print(query_weather("北京"))

print("\n=== 快递费测试 ===")
print(calculate_shipping(3))

print("\n=== 汇率测试 ===")
print(convert_usd_to_cny(100))