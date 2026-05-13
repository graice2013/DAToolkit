"""
数据集操作服务单元测试

测试 DatasetOperationService 的所有方法：
1. 集合操作：并集、交集、差集
2. 数据合并：merge、join
3. 数据追加：追加行、追加列、插入列
4. 数据转置：转置、透视转置
"""

import pytest
import pandas as pd
import numpy as np
from app.services.data_preparation_service import DatasetOperationService


# ==================== Fixtures ====================

@pytest.fixture
def sample_df1():
    """样本数据集1"""
    return pd.DataFrame({
        'id': [1, 2, 3, 4],
        'name': ['Alice', 'Bob', 'Charlie', 'David'],
        'value': [100, 200, 300, 400],
        'category': ['A', 'B', 'A', 'B'],
    })


@pytest.fixture
def sample_df2():
    """样本数据集2（与df1有部分重叠）"""
    return pd.DataFrame({
        'id': [3, 4, 5, 6],
        'name': ['Charlie', 'David', 'Eve', 'Frank'],
        'value': [300, 400, 500, 600],
        'category': ['A', 'B', 'C', 'C'],
    })


@pytest.fixture
def sample_df3():
    """样本数据集3（不同结构，用于merge测试）"""
    return pd.DataFrame({
        'id': [1, 2, 3, 5],
        'score': [85, 90, 78, 92],
        'grade': ['B', 'A', 'C', 'A'],
    })


@pytest.fixture
def empty_df():
    """空数据集"""
    return pd.DataFrame({'id': [], 'name': [], 'value': []})


# ==================== 1. 集合操作测试 (Set Operations) ====================

class TestSetOperations:
    """集合操作测试类"""

    def test_set_union_basic(self, sample_df1, sample_df2):
        """测试基本并集操作"""
        result = DatasetOperationService.set_union(sample_df1, sample_df2)

        assert "error" not in result
        assert result["operation"] == "union"
        assert result["rows_df1"] == 4
        assert result["rows_df2"] == 4
        # 有2行重复(id=3,4)，所以结果是6行
        assert result["rows_result"] == 6
        assert result["duplicates_removed"] == 2
        assert len(result["data"]) == 6

    def test_set_union_with_on(self, sample_df1, sample_df2):
        """测试指定列的并集操作"""
        result = DatasetOperationService.set_union(sample_df1, sample_df2, on=['id'])

        assert "error" not in result
        # 按id去重，id=3,4重复，结果应该是6行
        assert result["rows_result"] == 6

    def test_set_union_keep_last(self, sample_df1, sample_df2):
        """测试并集保留最后重复项"""
        result = DatasetOperationService.set_union(sample_df1, sample_df2, keep="last")

        assert "error" not in result
        assert result["rows_result"] == 6

    def test_set_union_with_empty(self, sample_df1, empty_df):
        """测试与空数据集的并集"""
        result = DatasetOperationService.set_union(sample_df1, empty_df)

        assert "error" not in result
        assert result["rows_result"] == 4
        assert result["duplicates_removed"] == 0

    def test_set_intersection_basic(self, sample_df1, sample_df2):
        """测试基本交集操作"""
        result = DatasetOperationService.set_intersection(sample_df1, sample_df2)

        assert "error" not in result
        assert result["operation"] == "intersection"
        assert result["rows_df1"] == 4
        assert result["rows_df2"] == 4
        # id=3,4的行在两个数据集中都存在
        assert result["rows_result"] == 2
        ids = [row['id'] for row in result["data"]]
        assert 3 in ids and 4 in ids

    def test_set_intersection_with_on(self, sample_df1, sample_df2):
        """测试指定列的交集操作"""
        result = DatasetOperationService.set_intersection(sample_df1, sample_df2, on=['category'])

        assert "error" not in result
        # category A和B在两个数据集中都存在
        # df1有2个A(id=1,3)和2个B(id=2,4)
        assert result["rows_result"] > 0

    def test_set_intersection_no_overlap(self, sample_df1):
        """测试无重叠数据的交集"""
        df_no_overlap = pd.DataFrame({
            'id': [10, 20],
            'name': ['Zoe', 'Wendy'],
            'value': [1000, 2000],
            'category': ['Z', 'W'],
        })
        result = DatasetOperationService.set_intersection(sample_df1, df_no_overlap)

        assert "error" not in result
        assert result["rows_result"] == 0

    def test_set_difference_left(self, sample_df1, sample_df2):
        """测试左差集 (df1 - df2)"""
        result = DatasetOperationService.set_difference(sample_df1, sample_df2, direction="left")

        assert "error" not in result
        assert result["operation"] == "difference"
        assert result["direction"] == "left"
        # id=1,2只在df1中
        assert result["rows_result"] == 2
        ids = [row['id'] for row in result["data"]]
        assert 1 in ids and 2 in ids

    def test_set_difference_right(self, sample_df1, sample_df2):
        """测试右差集 (df2 - df1)"""
        result = DatasetOperationService.set_difference(sample_df1, sample_df2, direction="right")

        assert "error" not in result
        assert result["direction"] == "right"
        # id=5,6只在df2中
        assert result["rows_result"] == 2
        ids = [row['id'] for row in result["data"]]
        assert 5 in ids and 6 in ids

    def test_set_difference_both(self, sample_df1, sample_df2):
        """测试对称差集"""
        result = DatasetOperationService.set_difference(sample_df1, sample_df2, direction="both")

        assert "error" not in result
        assert result["direction"] == "both"
        # id=1,2只在df1，id=5,6只在df2，共4行
        assert result["rows_result"] == 4

    def test_set_difference_with_on(self, sample_df1, sample_df2):
        """测试指定列的差集"""
        result = DatasetOperationService.set_difference(
            sample_df1, sample_df2, on=['category'], direction="left"
        )

        assert "error" not in result
        # category A和B在df1中，C只在df2中，所以差集是A和B的行
        # df1中A有2行(id=1,3)，B有2行(id=2,4)，共4行
        # 但交集操作返回的是df1中category在df2中存在的行
        # df2有A,B,C，所以df1的A,B都在df2中存在，差集为空
        # 实际上按category差集应该是df1中category不在df2中的行
        # df1有A,B，df2有A,B,C，所以差集为空
        assert result["rows_result"] == 0


# ==================== 2. 数据合并测试 (Merge Operations) ====================

class TestMergeOperations:
    """数据合并操作测试类"""

    def test_merge_datasets_inner(self, sample_df1, sample_df3):
        """测试内连接合并"""
        result = DatasetOperationService.merge_datasets(sample_df1, sample_df3, on='id', how='inner')

        assert "error" not in result
        assert result["operation"] == "merge"
        assert result["merge_type"] == "inner"
        assert result["rows_left"] == 4
        assert result["rows_right"] == 4
        # id=1,2,3在两个数据集中都存在
        assert result["rows_result"] == 3

    def test_merge_datasets_left(self, sample_df1, sample_df3):
        """测试左连接合并"""
        result = DatasetOperationService.merge_datasets(sample_df1, sample_df3, on='id', how='left')

        assert "error" not in result
        assert result["merge_type"] == "left"
        # 左表所有4行都保留
        assert result["rows_result"] == 4

    def test_merge_datasets_outer(self, sample_df1, sample_df3):
        """测试外连接合并"""
        result = DatasetOperationService.merge_datasets(sample_df1, sample_df3, on='id', how='outer')

        assert "error" not in result
        assert result["merge_type"] == "outer"
        # df1有id=1,2,3,4; df3有id=1,2,3,5
        # 外连接应该有id=1,2,3,4,5共5行
        assert result["rows_result"] == 5

    def test_merge_datasets_left_right_on(self, sample_df1, sample_df3):
        """测试使用left_on和right_on的合并"""
        result = DatasetOperationService.merge_datasets(
            sample_df1, sample_df3, left_on='id', right_on='id', how='inner'
        )

        assert "error" not in result
        assert result["rows_result"] == 3

    def test_merge_datasets_invalid_params(self, sample_df1, sample_df3):
        """测试无效的合并参数"""
        result = DatasetOperationService.merge_datasets(sample_df1, sample_df3)

        assert "error" in result
        assert "Must specify" in result["error"]

    def test_join_datasets_basic(self, sample_df1, sample_df3):
        """测试基本连接操作"""
        result = DatasetOperationService.join_datasets(sample_df1, sample_df3, on='id', how='inner')

        assert "error" not in result
        assert result["operation"] == "join"
        assert result["join_type"] == "inner"
        assert result["rows_result"] == 3

    def test_join_datasets_left(self, sample_df1, sample_df3):
        """测试左连接"""
        result = DatasetOperationService.join_datasets(sample_df1, sample_df3, on='id', how='left')

        assert "error" not in result
        assert result["join_type"] == "left"
        assert result["rows_result"] == 4

    def test_join_datasets_without_on(self, sample_df1):
        """测试不使用on参数的索引连接"""
        df_right = pd.DataFrame({
            'score': [85, 90, 78, 92],
        })
        result = DatasetOperationService.join_datasets(sample_df1, df_right, how='left')

        assert "error" not in result
        assert result["rows_result"] == 4


# ==================== 3. 数据追加测试 (Append Operations) ====================

class TestAppendOperations:
    """数据追加操作测试类"""

    def test_append_rows_basic(self, sample_df1):
        """测试基本追加行操作"""
        rows = [
            {'id': 5, 'name': 'Eve', 'value': 500, 'category': 'C'},
            {'id': 6, 'name': 'Frank', 'value': 600, 'category': 'C'},
        ]
        result = DatasetOperationService.append_rows(sample_df1, rows)

        assert "error" not in result
        assert result["operation"] == "append_rows"
        assert result["rows_before"] == 4
        assert result["rows_added"] == 2
        assert result["rows_after"] == 6
        assert len(result["data"]) == 6

    def test_append_rows_empty(self, sample_df1):
        """测试追加空行列表"""
        result = DatasetOperationService.append_rows(sample_df1, [])

        assert "error" not in result
        assert result["rows_added"] == 0
        assert result["rows_after"] == 4

    def test_append_columns_basic(self, sample_df1):
        """测试基本追加列操作"""
        columns = {
            'score': [85, 90, 78, 92],
            'grade': ['B', 'A', 'C', 'A'],
        }
        result = DatasetOperationService.append_columns(sample_df1, columns)

        assert "error" not in result
        assert result["operation"] == "append_columns"
        assert result["cols_before"] == 4
        assert result["cols_added"] == 2
        assert result["cols_after"] == 6
        assert 'score' in result["new_columns"]
        assert 'grade' in result["new_columns"]

    def test_append_columns_wrong_length(self, sample_df1):
        """测试追加长度不匹配的列"""
        columns = {
            'score': [85, 90],  # 长度不匹配
        }
        result = DatasetOperationService.append_columns(sample_df1, columns)

        assert "error" in result
        assert "length" in result["error"].lower()

    def test_insert_column_at_position(self, sample_df1):
        """测试在指定位置插入列"""
        values = [1000, 2000, 3000, 4000]
        result = DatasetOperationService.insert_column(sample_df1, 'bonus', values, position=1)

        assert "error" not in result
        assert result["operation"] == "insert_column"
        assert result["inserted_at"] == 1
        assert result["columns"][1] == 'bonus'

    def test_insert_column_after(self, sample_df1):
        """测试在某列之后插入"""
        values = [1000, 2000, 3000, 4000]
        result = DatasetOperationService.insert_column(sample_df1, 'bonus', values, after='name')

        assert "error" not in result
        # 'name'列在位置1，所以新列应该在位置2
        assert result["inserted_at"] == 2
        assert result["columns"][2] == 'bonus'

    def test_insert_column_at_end(self, sample_df1):
        """测试在末尾插入列"""
        values = [1000, 2000, 3000, 4000]
        result = DatasetOperationService.insert_column(sample_df1, 'bonus', values)

        assert "error" not in result
        assert result["columns"][-1] == 'bonus'

    def test_insert_column_wrong_length(self, sample_df1):
        """测试插入长度不匹配的列"""
        values = [1000, 2000]  # 长度不匹配
        result = DatasetOperationService.insert_column(sample_df1, 'bonus', values)

        assert "error" in result
        assert "length" in result["error"].lower()


# ==================== 4. 数据转置测试 (Transpose Operations) ====================

class TestTransposeOperations:
    """数据转置操作测试类"""

    def test_transpose_dataset_full(self, sample_df1):
        """测试完全转置"""
        result = DatasetOperationService.transpose_dataset(sample_df1)

        assert "error" not in result
        assert result["operation"] == "transpose"
        # 原shape (4,4)，转置后应该是(4,5)因为有index列
        assert result["original_shape"] == [4, 4]
        # 转置后行数等于原列数，列数等于原行数+1（index列）
        assert result["shape"][0] == 4
        assert result["shape"][1] == 5

    def test_transpose_dataset_with_id(self, sample_df1):
        """测试带标识列的转置（melt）"""
        result = DatasetOperationService.transpose_dataset(
            sample_df1, id_columns=['id', 'name'], var_name='metric', value_name='reading'
        )

        assert "error" not in result
        assert result["operation"] == "transpose"
        # id和name作为标识列，value和category被融化
        assert 'metric' in result["columns"]
        assert 'reading' in result["columns"]
        assert 'id' in result["columns"]
        assert 'name' in result["columns"]
        # 4行 * 2个值列 = 8行
        assert result["shape"][0] == 8

    def test_transpose_dataset_single_row(self):
        """测试单行数据转置"""
        df = pd.DataFrame({'A': [1], 'B': [2], 'C': [3]})
        result = DatasetOperationService.transpose_dataset(df)

        assert "error" not in result
        assert result["shape"][0] == 3  # 3列变成3行

    def test_pivot_transpose_basic(self):
        """测试基本透视转置"""
        # 长格式数据
        df_long = pd.DataFrame({
            'date': ['2024-01', '2024-01', '2024-02', '2024-02'],
            'product': ['A', 'B', 'A', 'B'],
            'sales': [100, 200, 150, 250],
        })
        result = DatasetOperationService.pivot_transpose(
            df_long, index='date', columns='product', values='sales'
        )

        assert "error" not in result
        assert result["operation"] == "pivot_transpose"
        # 2个月 * 2个产品变成2行，每行包含A和B的销售
        assert result["shape"][0] == 2
        # 列包括date + A + B
        assert result["shape"][1] == 3

    def test_pivot_transpose_with_agg(self):
        """测试带聚合的透视转置"""
        # 有重复数据需要聚合
        df_long = pd.DataFrame({
            'month': ['Jan', 'Jan', 'Jan', 'Feb', 'Feb', 'Feb'],
            'region': ['East', 'East', 'West', 'East', 'West', 'West'],
            'sales': [100, 150, 200, 120, 180, 220],
        })
        result = DatasetOperationService.pivot_transpose(
            df_long, index='month', columns='region', values='sales', aggfunc='sum'
        )

        assert "error" not in result
        # Jan的East应该是100+150=250
        jan_data = [row for row in result["data"] if row['month'] == 'Jan'][0]
        assert jan_data['East'] == 250


# ==================== 边界情况测试 ====================

class TestEdgeCases:
    """边界情况测试类"""

    def test_set_operations_with_different_columns(self, sample_df1):
        """测试列不同的数据集集合操作"""
        df_diff = pd.DataFrame({
            'id': [1, 2, 3],
            'score': [85, 90, 78],
        })
        # 应该使用df1的列
        result = DatasetOperationService.set_union(sample_df1, df_diff)

        assert "error" not in result
        # 列不同的数据集合并，pandas会填充NaN
        assert result["rows_result"] > 0

    def test_merge_with_duplicate_keys(self):
        """测试有重复键的合并"""
        df1 = pd.DataFrame({'key': [1, 1, 2], 'val1': ['a', 'b', 'c']})
        df2 = pd.DataFrame({'key': [1, 2, 2], 'val2': ['x', 'y', 'z']})
        result = DatasetOperationService.merge_datasets(df1, df2, on='key', how='inner')

        assert "error" not in result
        # key=1有2*1=2种组合，key=2有1*2=2种组合，共4行
        assert result["rows_result"] == 4

    def test_append_rows_partial_columns(self, sample_df1):
        """测试追加部分列的行"""
        rows = [
            {'id': 5, 'name': 'Eve'},  # 缺少value和category
        ]
        result = DatasetOperationService.append_rows(sample_df1, rows)

        assert "error" not in result
        assert result["rows_after"] == 5
        # 缺失的列会被填充为NaN
        new_row = [r for r in result["data"] if r['id'] == 5][0]
        assert new_row['name'] == 'Eve'

    def test_transpose_empty_dataset(self, empty_df):
        """测试空数据集转置"""
        result = DatasetOperationService.transpose_dataset(empty_df)

        assert "error" not in result
        # 空数据集转置后仍然是空
        assert result["shape"][0] == 3  # 3列变成3行

    def test_large_dataset_union(self):
        """测试大数据集的并集性能"""
        np.random.seed(42)  # 固定随机种子
        df1 = pd.DataFrame({
            'id': range(1000),
            'value': np.random.randn(1000),
        })
        df2 = pd.DataFrame({
            'id': range(500, 1500),
            'value': np.random.randn(1000),
        })
        result = DatasetOperationService.set_union(df1, df2)

        assert "error" not in result
        # 由于value列不同，所有行都被视为不同
        # 所以并集应该是2000行（不去重）
        assert result["rows_result"] == 2000
        # 如果按id去重，应该是1500行
        result_by_id = DatasetOperationService.set_union(df1, df2, on=['id'])
        assert result_by_id["rows_result"] == 1500


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
