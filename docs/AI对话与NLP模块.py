"""
AI对话与NLP处理模块

本模块提供AI对话系统的核心功能，包括：
1. 意图识别（Intent Classification）- 识别用户查询的意图类型
2. 对话管理（Conversation Management）- 维护多轮对话上下文
3. 自然语言处理（NLP Processing）- 中文分词、情感分析、关键词提取
4. 响应生成（Response Generation）- 根据意图生成AI回复

主要组件：
- Intent: 意图枚举类，定义所有支持的意图类型
- IntentResult: 意图识别结果数据类
- Entity: 实体提取结果数据类
- IntentClassifier: 意图分类器，使用正则表达式模式匹配
- ConversationManager: 对话管理器，管理会话历史和上下文
- NLPProcessor: NLP处理器，提供中文文本分析功能
- ResponseGenerator: 响应生成器，生成结构化的AI回复

作者: DataMind Team
版本: 1.0.0
"""

import json
import re
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class Intent(Enum):
    """
    意图枚举类
    
    定义AI助手支持的所有用户意图类型。
    每个意图对应一种特定的数据分析或交互需求。
    """
    DATA_OVERVIEW = "data_overview"      # 数据概览 - 查看数据集基本统计信息
    TREND_ANALYSIS = "trend_analysis"    # 趋势分析 - 分析数据随时间的变化
    COMPARISON = "comparison"            # 对比分析 - 比较不同维度或指标
    PREDICTION = "prediction"            # 预测分析 - 基于历史数据预测未来
    REPORT_GENERATE = "report_generate"  # 报告生成 - 生成数据分析报告
    CHART_CREATE = "chart_create"        # 图表创建 - 创建可视化图表
    DATA_CLEAN = "data_clean"            # 数据清洗 - 处理缺失值、重复值等
    QUESTION_ANSWER = "question_answer"  # 问答 - 回答数据相关问题
    GREETING = "greeting"                # 问候 - 用户打招呼
    UNKNOWN = "unknown"                  # 未知 - 无法识别的意图


@dataclass
class IntentResult:
    """
    意图识别结果数据类
    
    存储意图分类的结果信息，包括识别出的意图、置信度、
    提取的实体和建议的操作。
    
    属性:
        intent: 识别出的意图类型（Intent枚举值）
        confidence: 置信度分数（0.0-1.0），表示识别结果的可靠程度
        entities: 从用户输入中提取的实体信息字典
        suggested_actions: 针对该意图建议执行的操作列表
    """
    intent: Intent
    confidence: float
    entities: Dict[str, Any]
    suggested_actions: List[str]


@dataclass
class Entity:
    """
    提取的实体数据类
    
    表示从用户输入文本中提取的单个实体信息。
    
    属性:
        name: 实体名称/原始文本
        type: 实体类型（如日期、数字、维度等）
        value: 实体的标准化值
        confidence: 实体提取的置信度（0.0-1.0）
    """
    name: str
    type: str
    value: Any
    confidence: float


class IntentClassifier:
    """
    意图分类器
    
    使用关键词匹配和正则表达式模式识别用户输入的意图。
    支持中英文混合的意图识别，通过计算匹配分数确定最可能的意图。
    
    使用示例:
        classifier = IntentClassifier()
        result = classifier.classify("查看数据概览")
        print(result.intent)  # Intent.DATA_OVERVIEW
    """

    # 意图匹配模式字典
    # 每个意图对应一组正则表达式模式，用于匹配用户输入
    INTENT_PATTERNS = {
        Intent.DATA_OVERVIEW: [
            r'数据概览', r'数据概况', r'总.*多少', r'有多少',
            r'overview', r'summary', r'总览'
        ],
        Intent.TREND_ANALYSIS: [
            r'趋势', r'变化', r'增长', r'下降', r'走势',
            r'trend', r'growth', r'increase', r'decrease'
        ],
        Intent.COMPARISON: [
            r'对比', r'比较', r'差异', r'哪个.*高', r'哪个.*低',
            r'compare', r'difference', r'vs|versus'
        ],
        Intent.PREDICTION: [
            r'预测', r'未来', r'预计', r'将.*达到',
            r'forecast', r'predict', r'future'
        ],
        Intent.REPORT_GENERATE: [
            r'生成报告', r'导出报告', r'写报告',
            r'generate.*report', r'create.*report'
        ],
        Intent.CHART_CREATE: [
            r'画.*图', r'生成图表', r'可视化',
            r'chart', r'graph', r'visualize'
        ],
        Intent.DATA_CLEAN: [
            r'清洗', r'清理', r'处理.*数据',
            r'clean', r'handle.*missing', r'remove.*duplicate'
        ],
        Intent.GREETING: [
            r'你好', r'hi|hello|hey', r'在吗', r'早上好', r'下午好'
        ]
    }

    def classify(self, message: str) -> IntentResult:
        """
        对用户消息进行意图分类
        
        通过匹配预定义的正则表达式模式，识别用户输入的意图。
        计算每个意图的匹配分数，返回得分最高的意图。
        
        参数:
            message: 用户输入的消息文本
            
        返回值:
            IntentResult对象，包含识别的意图、置信度、实体和建议操作
            
        处理逻辑:
            1. 将消息转为小写进行统一匹配
            2. 遍历所有意图的模式，计算匹配分数
            3. 如果没有匹配到任何模式，返回UNKNOWN意图
            4. 提取实体信息
            5. 获取建议操作列表
        """
        # 将消息转为小写，便于不区分大小写的匹配
        message_lower = message.lower()

        # 计算每个意图的匹配分数
        intent_scores = {}
        for intent, patterns in self.INTENT_PATTERNS.items():
            score = 0
            for pattern in patterns:
                # 使用正则表达式搜索匹配，忽略大小写
                if re.search(pattern, message_lower, re.IGNORECASE):
                    score += 1  # 每个匹配的模式加1分
            if score > 0:
                intent_scores[intent] = score

        # 如果没有匹配到任何意图，返回UNKNOWN
        if not intent_scores:
            return IntentResult(
                intent=Intent.UNKNOWN,
                confidence=0.0,
                entities={},
                suggested_actions=['data_overview', 'trend_analysis']
            )

        # 选择得分最高的意图
        best_intent = max(intent_scores, key=intent_scores.get)
        # 计算置信度：匹配次数除以3，最高为1.0
        confidence = min(intent_scores[best_intent] / 3, 1.0)

        # 提取实体信息
        entities = self.extract_entities(message)

        # 返回完整的意图识别结果
        return IntentResult(
            intent=best_intent,
            confidence=confidence,
            entities=entities,
            suggested_actions=self.get_suggested_actions(best_intent)
        )

    def extract_entities(self, text: str) -> Dict[str, Any]:
        """
        从文本中提取实体信息
        
        识别并提取文本中的数字、日期、时间范围和维度关键词。
        
        参数:
            text: 待分析的文本
            
        返回值:
            包含提取实体的字典，可能的键包括：
            - 'numbers': 数字列表
            - 'dates': 日期字符串列表
            - 'time_range': 时间范围描述列表
            - 'dimension': 维度关键词
        """
        entities = {}

        # 提取数字（整数或小数）
        number_pattern = r'\d+(?:\.\d+)?'
        numbers = re.findall(number_pattern, text)
        if numbers:
            # 将提取的字符串数字转为浮点数
            entities['numbers'] = [float(n) for n in numbers]

        # 提取日期格式（如：2024-01-15、2024年1月15日）
        date_pattern = r'\d{4}[-/年]\d{1,2}[-/月]\d{1,2}日?'
        dates = re.findall(date_pattern, text)
        if dates:
            entities['dates'] = dates

        # 提取时间范围描述（如：最近、本月、Q1、30天等）
        time_pattern = r'(?:最近|过去)?(今日|本周|本月|今年|Q[1-4]|上半年|下半年|\d+天|\d+月|\d+年)'
        times = re.findall(time_pattern, text)
        if times:
            entities['time_range'] = times

        # 提取维度关键词（如：区域、产品、客户等）
        dimension_keywords = ['区域', '产品', '客户', '渠道', '部门', '行业']
        for keyword in dimension_keywords:
            if keyword in text:
                entities['dimension'] = keyword
                break  # 只取第一个匹配的维度

        return entities

    def get_suggested_actions(self, intent: Intent) -> List[str]:
        """
        根据意图获取建议的操作列表
        
        为每种意图类型预定义一组建议的系统操作，
        用于指导后续的数据处理流程。
        
        参数:
            intent: 识别的意图类型
            
        返回值:
            建议操作名称列表，如果意图未定义则返回空列表
        """
        actions_map = {
            Intent.DATA_OVERVIEW: ['get_summary', 'show_stats'],
            Intent.TREND_ANALYSIS: ['analyze_trend', 'show_chart'],
            Intent.COMPARISON: ['compare_items', 'show_ranking'],
            Intent.PREDICTION: ['predict_future', 'show_forecast'],
            Intent.REPORT_GENERATE: ['generate_report', 'preview_report'],
            Intent.CHART_CREATE: ['create_chart', 'show_options'],
            Intent.DATA_CLEAN: ['detect_issues', 'fix_issues'],
            Intent.GREETING: ['greet_back', 'offer_help']
        }
        return actions_map.get(intent, [])


class ConversationManager:
    """
    对话管理器
    
    管理多轮对话的会话历史，维护对话上下文。
    支持创建会话、添加消息、获取历史上下文等功能。
    
    特性:
    - 支持多个并发会话（通过conversation_id区分）
    - 自动维护系统提示词
    - 上下文窗口限制（默认最近10轮对话）
    - 时间戳记录
    
    使用示例:
        manager = ConversationManager()
        manager.create_conversation("conv_001", "project_001", "user_001")
        manager.add_message("conv_001", "user", "查看数据概览")
        context = manager.get_context("conv_001")
    """

    def __init__(self):
        """
        初始化对话管理器
        
        创建空的会话存储字典，设置默认上下文窗口大小。
        """
        # 存储所有会话的字典，key为conversation_id，value为消息列表
        self.conversations: Dict[str, List[Dict]] = {}
        # 上下文窗口大小，限制保留的历史对话轮数
        self.context_window = 10

    def create_conversation(self, conversation_id: str, project_id: str, user_id: str) -> Dict:
        """
        创建新会话
        
        初始化一个新的对话会话，添加系统提示词作为第一条消息。
        
        参数:
            conversation_id: 会话唯一标识符
            project_id: 关联的项目ID
            user_id: 用户ID
            
        返回值:
            包含会话ID和消息列表的字典
        """
        # 初始化会话，第一条消息为系统提示词
        self.conversations[conversation_id] = [
            {
                'role': 'system',
                'content': self._build_system_prompt(project_id),
                'timestamp': self._get_timestamp()
            }
        ]
        return {'conversation_id': conversation_id, 'messages': []}

    def add_message(self, conversation_id: str, role: str, content: str) -> Dict:
        """
        向会话添加消息
        
        将用户或助手的消息添加到指定会话的历史记录中。
        
        参数:
            conversation_id: 会话ID
            role: 消息角色（'user'或'assistant'）
            content: 消息内容
            
        返回值:
            添加的消息字典（包含角色、内容和时间戳）
            
        异常:
            ValueError: 如果会话ID不存在
        """
        # 检查会话是否存在
        if conversation_id not in self.conversations:
            raise ValueError(f"Conversation {conversation_id} not found")

        # 构建消息字典
        message = {
            'role': role,
            'content': content,
            'timestamp': self._get_timestamp()
        }
        # 添加到会话历史
        self.conversations[conversation_id].append(message)
        return message

    def get_context(self, conversation_id: str, max_turns: int = None) -> List[Dict]:
        """
        获取会话上下文
        
        获取指定会话的历史对话记录，以用户-助手对话对的形式返回。
        支持限制返回的对话轮数。
        
        参数:
            conversation_id: 会话ID
            max_turns: 最大返回的对话轮数，默认为self.context_window
            
        返回值:
            用户-助手对话对的列表，每个元素包含'user'和'assistant'键
            如果会话不存在则返回空列表
        """
        # 检查会话是否存在
        if conversation_id not in self.conversations:
            return []

        # 使用默认窗口大小或指定的轮数限制
        max_turns = max_turns or self.context_window
        messages = self.conversations[conversation_id]

        # 构建用户-助手对话对列表
        user_assistant_pairs = []
        for i in range(1, len(messages)):
            # 找到用户消息，并尝试获取对应的助手回复
            if messages[i]['role'] == 'user':
                pair = {
                    'user': messages[i]['content'],
                    # 检查下一条消息是否是助手回复
                    'assistant': messages[i + 1]['content'] if i + 1 < len(messages) and messages[i + 1]['role'] == 'assistant' else None
                }
                user_assistant_pairs.append(pair)

        # 返回最近的max_turns轮对话
        return user_assistant_pairs[-max_turns:] if user_assistant_pairs else []

    def _build_system_prompt(self, project_id: str) -> str:
        """
        构建系统提示词
        
        为AI助手生成系统级提示词，定义助手的能力和角色。
        
        参数:
            project_id: 项目ID，用于个性化提示词
            
        返回值:
            系统提示词字符串
        """
        return f"""你是一个专业的数据分析助手，隶属于项目 {project_id}。

你的能力包括：
1. 数据概览：提供数据集的基本统计信息
2. 趋势分析：分析数据随时间的变化趋势
3. 对比分析：比较不同维度之间的差异
4. 预测分析：基于历史数据预测未来趋势
5. 报告生成：生成专业的数据分析报告
6. 图表创建：创建各种类型的可视化图表

请始终以专业、友好、清晰的方式回答用户的问题。对于数据分析任务，请提供具体的数字和洞察。"""

    def _get_timestamp(self) -> str:
        """
        获取当前时间戳
        
        生成ISO格式的当前时间字符串。
        
        返回值:
            ISO格式的时间字符串
        """
        from datetime import datetime
        return datetime.now().isoformat()


class NLPProcessor:
    """
    自然语言处理器
    
    提供中文自然语言处理功能，包括分词、情感分析、关键词提取和文本摘要。
    依赖jieba（分词）和snownlp（情感分析）库。
    
    注意:
        如果未安装依赖库，处理器将回退到简单的字符串分割方法。
    
    使用示例:
        processor = NLPProcessor()
        words = processor.segment("今天天气很好")
        sentiment = processor.sentiment_analysis("这个产品非常棒")
        keywords = processor.extract_keywords("这是一段测试文本")
    """

    def __init__(self):
        """
        初始化NLP处理器
        
        尝试导入jieba和snownlp库，如果失败则设置available为False，
        后续操作将使用降级方案。
        """
        try:
            import jieba
            import snownlp
            self.jieba = jieba
            self.snownlp = snownlp
            self.available = True  # 标记依赖库是否可用
        except ImportError:
            self.available = False  # 依赖库未安装

    def segment(self, text: str) -> List[str]:
        """
        中文分词
        
        将中文文本切分成词语列表。
        
        参数:
            text: 待分词的中文文本
            
        返回值:
            分词结果列表。如果依赖库不可用，则按空格分割返回。
        """
        # 如果依赖库不可用，使用简单的空格分割作为降级方案
        if not self.available:
            return text.split()

        # 使用jieba进行中文分词
        return list(self.jieba.cut(text))

    def sentiment_analysis(self, text: str) -> Dict[str, Any]:
        """
        情感分析
        
        分析文本的情感倾向（正面、负面、中性）。
        
        参数:
            text: 待分析的文本
            
        返回值:
            包含情感分析结果的字典：
            - 'sentiment': 情感标签（'positive'/'negative'/'neutral'）
            - 'score': 情感分数（0.0-1.0，越接近1越正面）
            - 'keywords': 提取的关键词列表（可选）
        """
        # 依赖库不可用时返回中性结果
        if not self.available:
            return {'sentiment': 'neutral', 'score': 0.5}

        try:
            # 使用SnowNLP进行情感分析
            sn = self.snownlp(text)
            score = sn.sentiments

            # 根据分数判断情感倾向
            # >0.6为正面，<0.4为负面，否则为中性
            sentiment = 'positive' if score > 0.6 else 'negative' if score < 0.4 else 'neutral'

            return {
                'sentiment': sentiment,
                'score': float(score),
                'keywords': self.extract_keywords(text)
            }
        except:
            # 分析失败时返回中性结果
            return {'sentiment': 'neutral', 'score': 0.5}

    def extract_keywords(self, text: str, topk: int = 10) -> List[str]:
        """
        提取关键词
        
        使用TF-IDF算法从文本中提取关键词。
        
        参数:
            text: 待分析的文本
            topk: 返回的关键词数量，默认为10
            
        返回值:
            关键词列表，如果失败则返回空列表
        """
        # 依赖库不可用时返回空列表
        if not self.available:
            return []

        try:
            # 使用jieba的TF-IDF算法提取关键词
            from jieba import analyse
            keywords = analyse.extract_tags(text, topK=topk, withWeight=False)
            return keywords
        except:
            # 提取失败时返回空列表
            return []

    def summarize(self, text: str, max_length: int = 100) -> str:
        """
        文本摘要
        
        生成文本的简短摘要。如果依赖库不可用，则截取前max_length个字符。
        
        参数:
            text: 待摘要的长文本
            max_length: 摘要的最大长度（字符数）
            
        返回值:
            文本摘要字符串
        """
        # 依赖库不可用时截取前max_length个字符
        if not self.available:
            return text[:max_length]

        try:
            # 使用SnowNLP生成摘要，提取3个关键句子
            sn = self.snownlp(text)
            summary_sentences = sn.summary(3)
            # 返回第一个摘要句子，如果没有则截取原文
            return summary_sentences[0] if len(summary_sentences) > 0 else text[:max_length]
        except:
            # 摘要失败时截取前max_length个字符
            return text[:max_length]


class ResponseGenerator:
    """
    AI响应生成器
    
    根据意图识别结果和上下文信息，生成结构化的AI回复。
    支持多种回复类型，包括文本内容、操作按钮、图表配置等。
    
    使用示例:
        generator = ResponseGenerator()
        intent_result = IntentResult(Intent.DATA_OVERVIEW, 0.9, {}, [])
        context = {'stats': {'total_rows': 1000}}
        response = generator.generate(intent_result, context)
    """

    def generate(self, intent_result: IntentResult, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        根据意图生成响应
        
        根据识别出的意图类型，调用相应的生成方法构建回复。
        
        参数:
            intent_result: 意图识别结果
            context: 上下文信息（如统计数据、数据集信息等）
            
        返回值:
            结构化的响应字典，包含：
            - 'content': 回复文本内容
            - 'actions': 操作按钮列表
            - 'data_references': 数据引用列表
            - 'chart_config': 图表配置（如适用）
        """
        # 初始化响应结构
        response = {
            'content': '',
            'actions': [],
            'data_references': [],
            'chart_config': None
        }

        # 根据意图类型生成不同的响应
        if intent_result.intent == Intent.DATA_OVERVIEW:
            # 数据概览意图：生成概览响应并添加操作按钮
            response['content'] = self._generate_overview_response(context)
            response['actions'] = [
                {'type': 'button', 'label': '开始分析', 'payload': {'action': 'start_analysis'}},
                {'type': 'button', 'label': '查看详情', 'payload': {'action': 'show_details'}}
            ]

        elif intent_result.intent == Intent.TREND_ANALYSIS:
            # 趋势分析意图：生成趋势响应并配置折线图
            response['content'] = self._generate_trend_response(context, intent_result)
            response['chart_config'] = {'type': 'line', 'smooth': True}

        elif intent_result.intent == Intent.COMPARISON:
            # 对比分析意图：生成对比响应并配置柱状图
            response['content'] = self._generate_comparison_response(context, intent_result)
            response['chart_config'] = {'type': 'bar'}

        elif intent_result.intent == Intent.GREETING:
            # 问候意图：返回欢迎消息和快捷操作
            response['content'] = "你好！我是你的数据分析助手。我可以帮你分析数据、生成图表、撰写报告。请问有什么可以帮你的？"
            response['actions'] = [
                {'type': 'button', 'label': '分析数据', 'payload': {'action': 'start_analysis'}},
                {'type': 'button', 'label': '生成报告', 'payload': {'action': 'generate_report'}}
            ]

        else:
            # 其他意图：返回通用响应
            response['content'] = "我理解你的需求。让我帮你处理..."

        return response

    def _generate_overview_response(self, context: Dict[str, Any]) -> str:
        """
        生成数据概览响应
        
        根据上下文中的统计数据，生成格式化的数据概览回复。
        
        参数:
            context: 包含统计信息的上下文字典，期望包含'stats'键
            
        返回值:
            格式化的概览文本
        """
        # 获取统计数据
        stats = context.get('stats', {})

        # 如果没有统计数据，提示用户上传数据
        if not stats:
            return "请先上传或选择数据集，我将为你提供数据概览。"

        # 生成格式化的概览文本
        return f"""📊 数据概览：

• 总记录数：{stats.get('total_rows', 0):,} 条
• 数据字段：{stats.get('total_columns', 0)} 个
• 数据时间范围：{stats.get('date_range', '未知')}

我可以帮你进一步分析这个数据集，告诉我你想了解什么？"""

    def _generate_trend_response(self, context: Dict[str, Any], intent_result: IntentResult) -> str:
        """
        生成趋势分析响应
        
        根据提取的时间范围实体，生成趋势分析回复。
        
        参数:
            context: 上下文信息
            intent_result: 意图识别结果（用于获取时间范围实体）
            
        返回值:
            格式化的趋势分析文本
        """
        # 从实体中提取时间范围
        entities = intent_result.entities
        time_range = entities.get('time_range', ['近期'])[0] if entities.get('time_range') else '近期'

        # 生成趋势分析文本（示例数据）
        return f"""📈 {time_range}趋势分析：

根据数据分析，{time_range}呈现以下趋势：

1. **整体趋势**：呈现上升趋势，环比增长23.5%
2. **峰值**：出现在月末，达到月度最高点
3. **波动性**：中等波动，标准差为...

我可以为你生成详细的趋势图表，请告诉我你想要展示的时间范围？"""

    def _generate_comparison_response(self, context: Dict[str, Any], intent_result: IntentResult) -> str:
        """
        生成对比分析响应
        
        根据提取的维度实体，生成对比分析回复。
        
        参数:
            context: 上下文信息
            intent_result: 意图识别结果（用于获取维度实体）
            
        返回值:
            格式化的对比分析文本
        """
        # 从实体中提取维度信息
        entities = intent_result.entities
        dimension = entities.get('dimension', '各维度')

        # 生成对比分析文本（示例数据）
        return f"""📊 {dimension}对比分析：

各{dimension}的表现如下：

1. **华东区**：销售额最高，占比32%
2. **华南区**：增长最快，环比+45%
3. **华北区**：表现稳定，波动较小

需要我生成对比图表吗？"""

    def _get_timestamp(self) -> str:
        """
        获取当前时间戳
        
        生成格式化的当前时间字符串（时:分格式）。
        
        返回值:
            格式为'HH:MM'的时间字符串
        """
        from datetime import datetime
        return datetime.now().strftime('%H:%M')
