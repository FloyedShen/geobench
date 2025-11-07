# GeoBench 数据集构建 API 分析报告

## 概述

构建 GeoBench 数据集需要访问 **3 大类共 5 个 API**。除了 GeoGuessr API 需要认证外，其他 API 均可免费使用且无需注册。

---

## API 详细清单

### 1. GeoGuessr API ⚠️ **需要认证**

**用途**: 创建游戏并获取随机地理位置坐标

#### API 端点:

- **创建游戏**: `POST https://www.geoguessr.com/api/v3/games`
- **提交猜测**: `POST https://www.geoguessr.com/api/v3/games/{game_id}`
- **获取游戏状态**: `GET https://www.geoguessr.com/api/v3/games/{game_id}`

#### 认证方式:
- **必需**: NCFA Cookie
- **获取方法**:
  1. 在浏览器中登录 [GeoGuessr](https://www.geoguessr.com)
  2. 打开浏览器开发者工具 (F12)
  3. 进入 Application/Storage → Cookies → https://www.geoguessr.com
  4. 复制 `_ncfa` cookie 的值

#### 请求示例:
```python
headers = {
    "Content-Type": "application/json",
    "Cookie": f"_ncfa={NCFA}"
}

payload = {
    "map": None,  # 或指定地图ID
    "type": "standard",
    "timeLimit": 0,
    "forbidMoving": True,
    "forbidZooming": True,
    "forbidRotating": True
}
```

#### 代码位置:
- `geo2p/geoguessr.py:18-47` (创建游戏)
- `geo2p/geoguessr.py:49-92` (提交猜测和前进)

#### 费用:
- ✅ 免费 (需要 GeoGuessr 账号)
- 注意: GeoGuessr 账号可能需要订阅才能创建无限游戏

#### 参考资料:
- [GeoGuessr API 文档](https://github.com/EvickaStudio/GeoGuessr-API)

---

### 2. Google Street View APIs ✅ **无需认证**

这是一组用于获取街景全景图像的 API，完全免费且无需 API Key。

#### 2.1 Panorama ID 查询 API

**用途**: 根据经纬度查找最近的街景全景图 ID

- **端点**: `POST https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/SingleImageSearch`
- **认证**: ❌ 无需
- **费用**: ✅ 免费

**请求示例**:
```python
url = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/SingleImageSearch"
headers = {"Content-Type": "application/json+protobuf"}

lat, lng = 40.7128, -74.0060  # 纽约市
radius = 50  # 搜索半径（米）

payload = f'[["apiv3"],[[null,null,{lat},{lng}],{radius}],[[null,null,null,null,null,null,null,null,null,null,[null,null]],null,null,null,null,null,null,null,[1],null,[[[2,true,2]]]],[[2,6]]]'
```

**返回**: Panorama ID (字符串)

**代码位置**: `geo2p/pano.py:223-238`

---

#### 2.2 Panorama 元数据 API

**用途**: 获取全景图的尺寸、方向等元数据

- **端点**: `POST https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/GetMetadata`
- **认证**: ❌ 无需
- **费用**: ✅ 免费

**请求示例**:
```python
url = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/GetMetadata"
headers = {"Content-Type": "application/json+protobuf"}

request_data = [
    ["apiv3", None, None, None, "US", None, None, None, None, None, [[0]]],
    ["en", "US"],
    [[[2, pano_id]]],  # 官方全景图
    [[1, 2, 3, 4, 8, 6]]
]

# 对于非官方全景图（以 AF1Qip 开头），使用:
# [[[10, pano_id]]]
```

**返回数据**:
- `dimensions`: [高度, 宽度]
- `driving_direction`: 行驶方向（度数）

**代码位置**: `geo2p/pano.py:240-277`

---

#### 2.3 Street View 图像瓦片 API

**用途**: 下载全景图的图像瓦片并拼接成完整图像

- **端点**: `GET https://geo0.ggpht.com/cbk`
- **认证**: ❌ 无需
- **费用**: ✅ 免费

**请求参数**:
```python
params = {
    "cb_client": "apiv3",
    "panoid": "CAoSLE...",  # Panorama ID
    "output": "tile",
    "zoom": 4,  # 缩放级别 (通常使用4)
    "x": 0,     # 瓦片 X 坐标
    "y": 0      # 瓦片 Y 坐标
}
```

**图像规格**:
- Gen 4: 8192x4096 像素 (16x8 个 512x512 瓦片)
- Gen 3: 6656x3328 像素 (13x6.5 个 512x512 瓦片)
- 旧版本: 更小尺寸

**代码位置**:
- `geo2p/pano.py:130-157` (单个瓦片下载)
- `geo2p/pano.py:159-199` (官方全景图拼接)

---

#### 2.4 非官方全景图瓦片 API

**用途**: 下载用户上传的 360° 照片（Photo Sphere）

- **端点**: `GET https://lh3.ggpht.com/jsapi2/a/b/c/x{x}-y{y}-z{zoom}/{pano_id}`
- **认证**: ❌ 无需
- **费用**: ✅ 免费

**特征**:
- Panorama ID 以 `AF1Qip` 开头
- 瓦片大小: 512x512 像素

**代码位置**: `geo2p/pano.py:48-103` (非官方全景图处理)

---

### 3. BigDataCloud Reverse Geocoding API ✅ **无需认证**

**用途**: 将经纬度坐标转换为国家名称

- **端点**: `GET https://api.bigdatacloud.net/data/reverse-geocode-client`
- **认证**: ❌ 无需注册或 API Key
- **费用**: ✅ 完全免费

**请求参数**:
```python
params = {
    "latitude": 40.7128,
    "longitude": -74.0060,
    "localityLanguage": "en"
}
```

**返回数据**:
```json
{
  "countryName": "United States of America",
  "countryCode": "US",
  "principalSubdivision": "New York",
  "city": "New York",
  "locality": "Manhattan",
  ...
}
```

**使用限制**:
- 免费版: 50,000 次请求/月
- 速率限制: 1 次请求/秒

**代码位置**: `dataset.py:125-143`

---

## 配置步骤

### 第 1 步: 创建 .env 文件

```bash
cp SAMPLE.env .env
```

### 第 2 步: 配置 GeoGuessr 认证

1. 访问 [GeoGuessr](https://www.geoguessr.com) 并登录
2. 打开浏览器开发者工具 (按 F12)
3. 转到 **Application** 标签 (Chrome) 或 **Storage** 标签 (Firefox)
4. 在左侧导航中选择 **Cookies** → `https://www.geoguessr.com`
5. 找到 `_ncfa` cookie 并复制其值
6. 在 `.env` 文件中设置:
   ```
   NCFA=你复制的cookie值
   ```

### 第 3 步: 运行数据集生成

```bash
python dataset.py --num 50 --output test_dataset
```

---

## API 测试结果

由于当前测试环境的网络限制，无法直接测试 API 的可访问性。但根据代码分析和项目文档，这些 API 在正常网络环境下都是可用的。

### 预期 API 状态:

| API | 状态 | 认证 | 费用 |
|-----|------|------|------|
| GeoGuessr Game API | ✅ | ✅ 需要 NCFA | ⚠️ 需要账号 |
| Google Panorama ID Search | ✅ | ❌ 无需 | ✅ 免费 |
| Google Panorama Metadata | ✅ | ❌ 无需 | ✅ 免费 |
| Google Street View Tiles | ✅ | ❌ 无需 | ✅ 免费 |
| BigDataCloud Geocoding | ✅ | ❌ 无需 | ✅ 免费 |

---

## 潜在问题和解决方案

### 1. GeoGuessr API 认证失败

**症状**: HTTP 401 或 403 错误

**解决方案**:
- 确认已登录 GeoGuessr 账号
- 重新获取 NCFA cookie (cookie 可能过期)
- 检查 GeoGuessr 账号是否有游戏权限

### 2. Google API 返回空数据

**症状**: 无法找到 Panorama ID

**原因**: 某些位置可能没有街景数据

**解决方案**:
- 代码会自动跳过这些位置
- 增加搜索半径 (在 `pano.py:229` 修改 `radius` 值)

### 3. BigDataCloud API 速率限制

**症状**: HTTP 429 错误

**解决方案**:
- 添加请求之间的延迟
- 升级到付费计划（如需要更高频率）

---

## 总结

### ✅ 优势:
1. **大部分 API 免费**: 只有 GeoGuessr 需要账号
2. **无需 API Key**: Google APIs 无需注册
3. **稳定可靠**: 基于 Google 基础设施

### ⚠️ 注意事项:
1. **必需 GeoGuessr 账号**: 这是唯一的付费要求
2. **非官方 API**: Google 的内部 API 可能随时变更
3. **网络依赖**: 需要稳定的互联网连接

### 📝 建议:
- 在生产环境中添加重试逻辑
- 实现本地缓存减少 API 调用
- 监控 API 响应时间和错误率

---

## 相关资源

- **GeoGuessr API**: https://github.com/EvickaStudio/GeoGuessr-API
- **Google Street View API** (官方文档，但本项目使用内部 API): https://developers.google.com/maps/documentation/streetview
- **BigDataCloud**: https://www.bigdatacloud.com/free-api/free-reverse-geocode-to-city-api

---

*生成时间: 2025-11-07*
*测试脚本: `test_apis.py`*
