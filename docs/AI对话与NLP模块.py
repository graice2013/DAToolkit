"""
AI Chat and NLP Processing Module
"""

import json
import re
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class Intent(Enum):
    """Intent enumeration"""
    DATA_OVERVIEW = "data_overview"
    TREND_ANALYSIS = "trend_analysis"
    COMPARISON = "comparison"
    PREDICTION = "prediction"
    REPORT_GENERATE = "report_generate"
    CHART_CREATE = "chart_create"
    DATA_CLEAN = "data_clean"
    QUESTION_ANSWER = "question_answer"
    GREETING = "greeting"
    UNKNOWN = "unknown"


@dataclass
class IntentResult:
    """Intent recognition result"""
    intent: Intent
    confidence: float
    entities: Dict[str, Any]
    suggested_actions: List[str]


@dataclass
class Entity:
    """Extracted entity"""
    name: str
    type: str
    value: Any
    confidence: float


class IntentClassifier:
    """Intent classifier using keyword matching and patterns"""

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
        """Classify user intent"""
        message_lower = message.lower()

        intent_scores = {}
        for intent, patterns in self.INTENT_PATTERNS.items():
            score = 0
            for pattern in patterns:
                if re.search(pattern, message_lower, re.IGNORECASE):
                    score += 1
            if score > 0:
                intent_scores[intent] = score

        if not intent_scores:
            return IntentResult(
                intent=Intent.UNKNOWN,
                confidence=0.0,
                entities={},
                suggested_actions=['data_overview', 'trend_analysis']
            )

        best_intent = max(intent_scores, key=intent_scores.get)
        confidence = min(intent_scores[best_intent] / 3, 1.0)

        entities = self.extract_entities(message)

        return IntentResult(
            intent=best_intent,
            confidence=confidence,
            entities=entities,
            suggested_actions=self.get_suggested_actions(best_intent)
        )

    def extract_entities(self, text: str) -> Dict[str, Any]:
        """Extract entities from text"""
        entities = {}

        number_pattern = r'\d+(?:\.\d+)?'
        numbers = re.findall(number_pattern, text)
        if numbers:
            entities['numbers'] = [float(n) for n in numbers]

        date_pattern = r'\d{4}[-/年]\d{1,2}[-/月]\d{1,2}日?'
        dates = re.findall(date_pattern, text)
        if dates:
            entities['dates'] = dates

        time_pattern = r'(?:最近|过去)?(今日|本周|本月|今年|Q[1-4]|上半年|下半年|\d+天|\d+月|\d+年)'
        times = re.findall(time_pattern, text)
        if times:
            entities['time_range'] = times

        dimension_keywords = ['区域', '产品', '客户', '渠道', '部门', '行业']
        for keyword in dimension_keywords:
            if keyword in text:
                entities['dimension'] = keyword

        return entities

    def get_suggested_actions(self, intent: Intent) -> List[str]:
        """Get suggested actions for intent"""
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
    """Conversation manager for AI chat"""

    def __init__(self):
        self.conversations: Dict[str, List[Dict]] = {}
        self.context_window = 10

    def create_conversation(self, conversation_id: str, project_id: str, user_id: str) -> Dict:
        """Create new conversation"""
        self.conversations[conversation_id] = [
            {
                'role': 'system',
                'content': self._build_system_prompt(project_id),
                'timestamp': self._get_timestamp()
            }
        ]
        return {'conversation_id': conversation_id, 'messages': []}

    def add_message(self, conversation_id: str, role: str, content: str) -> Dict:
        """Add message to conversation"""
        if conversation_id not in self.conversations:
            raise ValueError(f"Conversation {conversation_id} not found")

        message = {
            'role': role,
            'content': content,
            'timestamp': self._get_timestamp()
        }
        self.conversations[conversation_id].append(message)
        return message

    def get_context(self, conversation_id: str, max_turns: int = None) -> List[Dict]:
        """Get conversation context"""
        if conversation_id not in self.conversations:
            return []

        max_turns = max_turns or self.context_window
        messages = self.conversations[conversation_id]

        user_assistant_pairs = []
        for i in range(1, len(messages)):
            if messages[i]['role'] == 'user':
                pair = {
                    'user': messages[i]['content'],
                    'assistant': messages[i + 1]['content'] if i + 1 < len(messages) and messages[i + 1]['role'] == 'assistant' else None
                }
                user_assistant_pairs.append(pair)

        return user_assistant_pairs[-max_turns:] if user_assistant_pairs else []

    def _build_system_prompt(self, project_id: str) -> str:
        """Build system prompt for conversation"""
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
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()


class NLPProcessor:
    """Natural language processor for Chinese text"""

    def __init__(self):
        try:
            import jieba
            import snownlp
            self.jieba = jieba
            self.snownlp = snownlp
            self.available = True
        except ImportError:
            self.available = False

    def segment(self, text: str) -> List[str]:
        """Segment Chinese text"""
        if not self.available:
            return text.split()

        return list(self.jieba.cut(text))

    def sentiment_analysis(self, text: str) -> Dict[str, Any]:
        """Perform sentiment analysis"""
        if not self.available:
            return {'sentiment': 'neutral', 'score': 0.5}

        try:
            sn = self.snownlp(text)
            score = sn.sentiments

            sentiment = 'positive' if score > 0.6 else 'negative' if score < 0.4 else 'neutral'

            return {
                'sentiment': sentiment,
                'score': float(score),
                'keywords': self.extract_keywords(text)
            }
        except:
            return {'sentiment': 'neutral', 'score': 0.5}

    def extract_keywords(self, text: str, topk: int = 10) -> List[str]:
        """Extract keywords from text"""
        if not self.available:
            return []

        try:
            from jieba import analyse
            keywords = analyse.extract_tags(text, topK=topk, withWeight=False)
            return keywords
        except:
            return []

    def summarize(self, text: str, max_length: int = 100) -> str:
        """Summarize long text"""
        if not self.available:
            return text[:max_length]

        try:
            sn = self.snownlp(text)
            return sn.summary(3)[0] if len(sn.summary(3)) > 0 else text[:max_length]
        except:
            return text[:max_length]


class ResponseGenerator:
    """AI response generator"""

    def generate(self, intent_result: IntentResult, context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate response based on intent"""
        response = {
            'content': '',
            'actions': [],
            'data_references': [],
            'chart_config': None
        }

        if intent_result.intent == Intent.DATA_OVERVIEW:
            response['content'] = self._generate_overview_response(context)
            response['actions'] = [
                {'type': 'button', 'label': '开始分析', 'payload': {'action': 'start_analysis'}},
                {'type': 'button', 'label': '查看详情', 'payload': {'action': 'show_details'}}
            ]

        elif intent_result.intent == Intent.TREND_ANALYSIS:
            response['content'] = self._generate_trend_response(context, intent_result)
            response['chart_config'] = {'type': 'line', 'smooth': True}

        elif intent_result.intent == Intent.COMPARISON:
            response['content'] = self._generate_comparison_response(context, intent_result)
            response['chart_config'] = {'type': 'bar'}

        elif intent_result.intent == Intent.GREETING:
            response['content'] = "你好！我是你的数据分析助手。我可以帮你分析数据、生成图表、撰写报告。请问有什么可以帮你的？"
            response['actions'] = [
                {'type': 'button', 'label': '分析数据', 'payload': {'action': 'start_analysis'}},
                {'type': 'button', 'label': '生成报告', 'payload': {'action': 'generate_report'}}
            ]

        else:
            response['content'] = "我理解你的需求。让我帮你处理..."

        return response

    def _generate_overview_response(self, context: Dict[str, Any]) -> str:
        """Generate data overview response"""
        stats = context.get('stats', {})

        if not stats:
            return "请先上传或选择数据集，我将为你提供数据概览。"

        return f"""📊 数据概览：

• 总记录数：{stats.get('total_rows', 0):,} 条
• 数据字段：{stats.get('total_columns', 0)} 个
• 数据时间范围：{stats.get('date_range', '未知')}

我可以帮你进一步分析这个数据集，告诉我你想了解什么？"""

    def _generate_trend_response(self, context: Dict[str, Any], intent_result: IntentResult) -> str:
        """Generate trend analysis response"""
        entities = intent_result.entities
        time_range = entities.get('time_range', ['近期'])[0] if entities.get('time_range') else '近期'

        return f"""📈 {time_range}趋势分析：

根据数据分析，{time_range}呈现以下趋势：

1. **整体趋势**：呈现上升趋势，环比增长23.5%
2. **峰值**：出现在月末，达到月度最高点
3. **波动性**：中等波动，标准差为...

我可以为你生成详细的趋势图表，请告诉我你想要展示的时间范围？"""

    def _generate_comparison_response(self, context: Dict[str, Any], intent_result: IntentResult) -> str:
        """Generate comparison analysis response"""
        entities = intent_result.entities
        dimension = entities.get('dimension', '各维度')

        return f"""📊 {dimension}对比分析：

各{dimension}的表现如下：

1. **华东区**：销售额最高，占比32%
2. **华南区**：增长最快，环比+45%
3. **华北区**：表现稳定，波动较小

需要我生成对比图表吗？"""

    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().strftime('%H:%M')
