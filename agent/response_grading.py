from typing import Dict, Any, List
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema.output_parser import StrOutputParser
import json
from datetime import datetime
import os

class ResponseGrading:
    """Grades responses for accuracy, completeness, and relevance."""
    
    def __init__(self, grading_model: str = "gpt-4", temperature: float = 0.1):
        self.llm = ChatOpenAI(
            model_name=grading_model,
            temperature=temperature
        )
        self._setup_grading_chain()
    
    def _setup_grading_chain(self):
        """Set up the grading chain with prompt template."""
        grading_template = """You are an expert evaluator tasked with grading AI responses for accuracy, completeness, and relevance.

Please evaluate the following response based on the provided context and question.

Question: {question}

Context Sources:
{context_sources}

AI Response: {response}

Please provide a detailed evaluation in the following JSON format:
{{
    "accuracy_score": <score from 1-10>,
    "completeness_score": <score from 1-10>,
    "relevance_score": <score from 1-10>,
    "overall_score": <average of the three scores>,
    "accuracy_feedback": "<detailed feedback on accuracy>",
    "completeness_feedback": "<detailed feedback on completeness>",
    "relevance_feedback": "<detailed feedback on relevance>",
    "strengths": ["<list of strengths>"],
    "weaknesses": ["<list of weaknesses>"],
    "suggestions": ["<list of improvement suggestions>"],
    "source_utilization": {{
        "excel_sources_used": <number>,
        "document_sources_used": <number>,
        "public_sources_used": <number>,
        "source_balance": "<assessment of source balance>"
    }}
}}

Evaluation Criteria:
- Accuracy (1-10): How factually correct is the response based on the provided context?
- Completeness (1-10): How well does the response address all aspects of the question?
- Relevance (1-10): How relevant and focused is the response to the specific question asked?

Please be thorough and constructive in your evaluation."""

        self.grading_prompt = ChatPromptTemplate.from_template(grading_template)
        
        self.grading_chain = (
            self.grading_prompt
            | self.llm
            | StrOutputParser()
        )
    
    def grade_response(self, question: str, response: str, context_sources: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Grade a response based on the question and context sources."""
        try:
            # Format context sources for the prompt
            formatted_sources = self._format_context_sources(context_sources)
            
            # Get grading from LLM
            grading_text = self.grading_chain.invoke({
                "question": question,
                "response": response,
                "context_sources": formatted_sources
            })
            
            # Parse JSON response
            try:
                grading_data = json.loads(grading_text)
            except json.JSONDecodeError:
                # If JSON parsing fails, create a basic structure
                grading_data = {
                    "accuracy_score": 5,
                    "completeness_score": 5,
                    "relevance_score": 5,
                    "overall_score": 5,
                    "accuracy_feedback": "Unable to parse detailed feedback",
                    "completeness_feedback": "Unable to parse detailed feedback",
                    "relevance_feedback": "Unable to parse detailed feedback",
                    "strengths": ["Response provided"],
                    "weaknesses": ["Unable to evaluate"],
                    "suggestions": ["Improve response format"],
                    "source_utilization": {
                        "excel_sources_used": 0,
                        "document_sources_used": 0,
                        "public_sources_used": 0,
                        "source_balance": "Unable to assess"
                    }
                }
            
            # Add metadata
            grading_data["timestamp"] = datetime.now().isoformat()
            grading_data["question"] = question
            grading_data["response_length"] = len(response)
            grading_data["context_sources_count"] = len(context_sources)
            
            return grading_data
            
        except Exception as e:
            print(f"Error in response grading: {e}")
            return {
                "accuracy_score": 1,
                "completeness_score": 1,
                "relevance_score": 1,
                "overall_score": 1,
                "accuracy_feedback": f"Error in grading: {str(e)}",
                "completeness_feedback": f"Error in grading: {str(e)}",
                "relevance_feedback": f"Error in grading: {str(e)}",
                "strengths": [],
                "weaknesses": ["Grading system error"],
                "suggestions": ["Fix grading system"],
                "source_utilization": {
                    "excel_sources_used": 0,
                    "document_sources_used": 0,
                    "public_sources_used": 0,
                    "source_balance": "Unable to assess"
                },
                "timestamp": datetime.now().isoformat(),
                "error": str(e)
            }
    
    def _format_context_sources(self, context_sources: List[Dict[str, Any]]) -> str:
        """Format context sources for the grading prompt."""
        formatted = []
        
        excel_sources = [s for s in context_sources if s.get("source_type") == "excel"]
        doc_sources = [s for s in context_sources if s.get("source_type") == "document"]
        public_sources = [s for s in context_sources if s.get("source_type") == "public_corpus"]
        
        if excel_sources:
            formatted.append("Excel Data Sources:")
            for i, source in enumerate(excel_sources[:3], 1):  # Limit to top 3
                formatted.append(f"{i}. {source.get('content', '')[:300]}...")
        
        if doc_sources:
            formatted.append("\nDocument Sources:")
            for i, source in enumerate(doc_sources[:3], 1):  # Limit to top 3
                formatted.append(f"{i}. {source.get('content', '')[:300]}...")
        
        if public_sources:
            formatted.append("\nPublic Corpus Sources:")
            for i, source in enumerate(public_sources[:2], 1):  # Limit to top 2
                formatted.append(f"{i}. {source.get('content', '')[:300]}...")
        
        return "\n".join(formatted) if formatted else "No context sources provided"
    
    def save_grading_result(self, grading_result: Dict[str, Any], output_dir: str):
        """Save grading result to a file."""
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"grading_result_{timestamp}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(grading_result, f, indent=2, ensure_ascii=False)
        
        print(f"Grading result saved to: {filepath}")
        return filepath
    
    def get_grading_summary(self, grading_result: Dict[str, Any]) -> str:
        """Get a human-readable summary of the grading result."""
        summary = f"""
Response Grading Summary:
========================

Overall Score: {grading_result.get('overall_score', 'N/A')}/10

Individual Scores:
- Accuracy: {grading_result.get('accuracy_score', 'N/A')}/10
- Completeness: {grading_result.get('completeness_score', 'N/A')}/10
- Relevance: {grading_result.get('relevance_score', 'N/A')}/10

Strengths:
{chr(10).join(f"- {strength}" for strength in grading_result.get('strengths', []))}

Weaknesses:
{chr(10).join(f"- {weakness}" for weakness in grading_result.get('weaknesses', []))}

Suggestions:
{chr(10).join(f"- {suggestion}" for suggestion in grading_result.get('suggestions', []))}

Source Utilization:
- Excel sources used: {grading_result.get('source_utilization', {}).get('excel_sources_used', 0)}
- Document sources used: {grading_result.get('source_utilization', {}).get('document_sources_used', 0)}
- Public sources used: {grading_result.get('source_utilization', {}).get('public_sources_used', 0)}
- Source balance: {grading_result.get('source_utilization', {}).get('source_balance', 'N/A')}
"""
        return summary


