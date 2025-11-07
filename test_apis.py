#!/usr/bin/env python3
"""
API测试脚本 - 测试GeoBench数据集构建所需的所有API
"""
import asyncio
import aiohttp
import json
from typing import Dict, List

class APITester:
    def __init__(self):
        self.results = []

    async def test_bigdatacloud_geocoding(self):
        """测试 BigDataCloud 反向地理编码 API"""
        api_name = "BigDataCloud Reverse Geocoding"
        url = "https://api.bigdatacloud.net/data/reverse-geocode-client"

        try:
            async with aiohttp.ClientSession() as session:
                params = {
                    "latitude": 40.7128,
                    "longitude": -74.0060,
                    "localityLanguage": "en"
                }

                async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    status = response.status
                    if status == 200:
                        data = await response.json()
                        country = data.get('countryName', 'N/A')
                        self.results.append({
                            "api": api_name,
                            "url": url,
                            "status": "✅ 可访问",
                            "auth_required": "❌ 无需认证",
                            "free": "✅ 免费使用",
                            "test_result": f"成功获取国家: {country}",
                            "notes": "完全免费，无需注册或API key"
                        })
                    else:
                        self.results.append({
                            "api": api_name,
                            "url": url,
                            "status": f"⚠️  HTTP {status}",
                            "auth_required": "❌ 无需认证",
                            "free": "✅ 免费使用",
                            "test_result": "请求失败",
                            "notes": "API可能暂时不可用"
                        })
        except Exception as e:
            self.results.append({
                "api": api_name,
                "url": url,
                "status": "❌ 无法访问",
                "auth_required": "❌ 无需认证",
                "free": "✅ 免费使用",
                "test_result": f"错误: {str(e)}",
                "notes": "网络错误或API不可用"
            })

    async def test_google_panoid_search(self):
        """测试 Google Maps Panorama ID 搜索 API"""
        api_name = "Google Maps Panorama ID Search"
        url = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/SingleImageSearch"

        try:
            async with aiohttp.ClientSession() as session:
                headers = {"Content-Type": "application/json+protobuf"}
                lat, lng = 40.7128, -74.0060
                radius = 50
                payload = f'[["apiv3"],[[null,null,{lat},{lng}],{radius}],[[null,null,null,null,null,null,null,null,null,null,[null,null]],null,null,null,null,null,null,null,[1],null,[[[2,true,2]]]],[[2,6]]]'

                async with session.post(url, data=payload, headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    status = response.status
                    if status == 200:
                        data = await response.json()
                        pano_id = data[1][1][1] if len(data) > 1 else "N/A"
                        self.results.append({
                            "api": api_name,
                            "url": url,
                            "status": "✅ 可访问",
                            "auth_required": "❌ 无需认证",
                            "free": "✅ 免费使用",
                            "test_result": f"成功获取 Panorama ID: {pano_id[:20]}...",
                            "notes": "Google内部API，无需key，但可能不稳定"
                        })
                    else:
                        self.results.append({
                            "api": api_name,
                            "url": url,
                            "status": f"⚠️  HTTP {status}",
                            "auth_required": "❌ 无需认证",
                            "free": "✅ 免费使用",
                            "test_result": "请求失败",
                            "notes": "Google内部API，可能随时变更"
                        })
        except Exception as e:
            self.results.append({
                "api": api_name,
                "url": url,
                "status": "❌ 无法访问",
                "auth_required": "❌ 无需认证",
                "free": "✅ 免费使用",
                "test_result": f"错误: {str(e)}",
                "notes": "网络错误或API变更"
            })

    async def test_google_pano_metadata(self):
        """测试 Google Maps Panorama 元数据 API"""
        api_name = "Google Maps Panorama Metadata"
        url = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/GetMetadata"

        try:
            async with aiohttp.ClientSession() as session:
                headers = {"Content-Type": "application/json+protobuf"}
                # 使用一个已知的panorama ID进行测试
                test_pano_id = "CAoSLEFGMVFpcE5RLUdfMzBKZUhVeHpYM0JjRmFyNmxrSVVpUk1WYmJ5b3IzcjBn"
                request_data = [
                    ["apiv3",None,None,None,"US",None,None,None,None,None,[[0]]],
                    ["en","US"],
                    [[[2,test_pano_id]]],
                    [[1,2,3,4,8,6]]
                ]

                async with session.post(url, json=request_data, headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    status = response.status
                    if status == 200:
                        data = await response.json()
                        self.results.append({
                            "api": api_name,
                            "url": url,
                            "status": "✅ 可访问",
                            "auth_required": "❌ 无需认证",
                            "free": "✅ 免费使用",
                            "test_result": "成功获取元数据",
                            "notes": "Google内部API，无需key，但可能不稳定"
                        })
                    else:
                        self.results.append({
                            "api": api_name,
                            "url": url,
                            "status": f"⚠️  HTTP {status}",
                            "auth_required": "❌ 无需认证",
                            "free": "✅ 免费使用",
                            "test_result": "请求失败",
                            "notes": "Google内部API，可能随时变更"
                        })
        except Exception as e:
            self.results.append({
                "api": api_name,
                "url": url,
                "status": "❌ 无法访问",
                "auth_required": "❌ 无需认证",
                "free": "✅ 免费使用",
                "test_result": f"错误: {str(e)}",
                "notes": "网络错误或API变更"
            })

    async def test_google_streetview_tiles(self):
        """测试 Google Street View 图像瓦片 API"""
        api_name = "Google Street View Tiles"
        url = "https://geo0.ggpht.com/cbk"

        try:
            async with aiohttp.ClientSession() as session:
                params = {
                    "cb_client": "apiv3",
                    "panoid": "CAoSLEFGMVFpcE5RLUdfMzBKZUhVeHpYM0JjRmFyNmxrSVVpUk1WYmJ5b3IzcjBn",
                    "output": "tile",
                    "zoom": 4,
                    "x": 0,
                    "y": 0
                }

                async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    status = response.status
                    if status == 200:
                        content_type = response.headers.get('Content-Type', '')
                        if 'image' in content_type:
                            self.results.append({
                                "api": api_name,
                                "url": url,
                                "status": "✅ 可访问",
                                "auth_required": "❌ 无需认证",
                                "free": "✅ 免费使用",
                                "test_result": "成功获取图像瓦片",
                                "notes": "官方API，稳定可用，无需注册"
                            })
                        else:
                            self.results.append({
                                "api": api_name,
                                "url": url,
                                "status": "⚠️  响应异常",
                                "auth_required": "❌ 无需认证",
                                "free": "✅ 免费使用",
                                "test_result": f"Content-Type: {content_type}",
                                "notes": "返回了非图像内容"
                            })
                    else:
                        self.results.append({
                            "api": api_name,
                            "url": url,
                            "status": f"⚠️  HTTP {status}",
                            "auth_required": "❌ 无需认证",
                            "free": "✅ 免费使用",
                            "test_result": "请求失败",
                            "notes": "可能需要有效的panorama ID"
                        })
        except Exception as e:
            self.results.append({
                "api": api_name,
                "url": url,
                "status": "❌ 无法访问",
                "auth_required": "❌ 无需认证",
                "free": "✅ 免费使用",
                "test_result": f"错误: {str(e)}",
                "notes": "网络错误"
            })

    async def test_geoguessr_api(self):
        """测试 GeoGuessr API"""
        api_name = "GeoGuessr Game API"
        url = "https://www.geoguessr.com/api/v3/games"

        try:
            async with aiohttp.ClientSession() as session:
                # 测试不带认证的请求
                headers = {"Content-Type": "application/json"}
                payload = {
                    "map": None,
                    "type": "standard",
                    "timeLimit": 0,
                    "forbidMoving": True,
                    "forbidZooming": True,
                    "forbidRotating": True
                }

                async with session.post(url, headers=headers, json=payload, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    status = response.status
                    if status == 200:
                        self.results.append({
                            "api": api_name,
                            "url": url,
                            "status": "✅ 可访问",
                            "auth_required": "⚠️  需要NCFA cookie",
                            "free": "⚠️  需要GeoGuessr账号",
                            "test_result": "API端点可访问",
                            "notes": "需要GeoGuessr账号登录后获取NCFA cookie"
                        })
                    elif status == 401 or status == 403:
                        self.results.append({
                            "api": api_name,
                            "url": url,
                            "status": "✅ 可访问(需要认证)",
                            "auth_required": "✅ 必须认证",
                            "free": "⚠️  需要GeoGuessr账号",
                            "test_result": "需要认证才能使用",
                            "notes": "必须从GeoGuessr网站登录后获取NCFA cookie。参考: https://github.com/EvickaStudio/GeoGuessr-API"
                        })
                    else:
                        self.results.append({
                            "api": api_name,
                            "url": url,
                            "status": f"⚠️  HTTP {status}",
                            "auth_required": "✅ 必须认证",
                            "free": "⚠️  需要GeoGuessr账号",
                            "test_result": f"HTTP状态码: {status}",
                            "notes": "需要有效的NCFA cookie"
                        })
        except Exception as e:
            self.results.append({
                "api": api_name,
                "url": url,
                "status": "❌ 无法访问",
                "auth_required": "✅ 必须认证",
                "free": "⚠️  需要GeoGuessr账号",
                "test_result": f"错误: {str(e)}",
                "notes": "网络错误或API不可用"
            })

    async def run_all_tests(self):
        """运行所有API测试"""
        print("🔍 开始测试 GeoBench 数据集构建所需的 API...\n")

        # 并行运行所有测试
        await asyncio.gather(
            self.test_bigdatacloud_geocoding(),
            self.test_google_panoid_search(),
            self.test_google_pano_metadata(),
            self.test_google_streetview_tiles(),
            self.test_geoguessr_api()
        )

        self.print_results()

    def print_results(self):
        """打印测试结果"""
        print("=" * 100)
        print("API 测试结果汇总")
        print("=" * 100)
        print()

        for i, result in enumerate(self.results, 1):
            print(f"【{i}】{result['api']}")
            print(f"    URL: {result['url']}")
            print(f"    状态: {result['status']}")
            print(f"    需要认证: {result['auth_required']}")
            print(f"    费用: {result['free']}")
            print(f"    测试结果: {result['test_result']}")
            print(f"    备注: {result['notes']}")
            print()

        print("=" * 100)
        print("总结")
        print("=" * 100)
        print()
        print("📋 构建数据集需要的API清单:")
        print()
        print("1️⃣  GeoGuessr API (www.geoguessr.com)")
        print("   - 用途: 创建游戏并获取随机地理位置")
        print("   - 认证: ✅ 需要 (NCFA cookie)")
        print("   - 如何获取: 在GeoGuessr网站登录后，从浏览器cookies中提取NCFA值")
        print("   - 教程: https://github.com/EvickaStudio/GeoGuessr-API#authentication")
        print()
        print("2️⃣  Google Street View APIs (maps.googleapis.com)")
        print("   - 用途: 获取街景全景图像")
        print("   - 认证: ❌ 无需认证")
        print("   - 费用: ✅ 免费")
        print("   - 说明: 使用Google内部API，无需API key")
        print()
        print("3️⃣  BigDataCloud Reverse Geocoding API")
        print("   - 用途: 将经纬度转换为国家名称")
        print("   - 认证: ❌ 无需认证")
        print("   - 费用: ✅ 免费")
        print("   - 限制: 每月50,000次免费请求")
        print()
        print("⚙️  配置步骤:")
        print("1. 创建 .env 文件 (参考 SAMPLE.env)")
        print("2. 登录 GeoGuessr 账号")
        print("3. 从浏览器中提取 NCFA cookie 值")
        print("4. 在 .env 文件中设置: NCFA=你的cookie值")
        print()
        print("✅ 除了 GeoGuessr API，其他所有API都无需注册和配置！")

async def main():
    tester = APITester()
    await tester.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())
