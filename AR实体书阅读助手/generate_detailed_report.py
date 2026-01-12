# -*- coding: utf-8 -*-
"""生成详细版毕业综合实践报告 - 主文件"""
import sys
sys.path.append('.')

from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

# 导入章节内容
from report_chapters_1_3 import (
    add_chapter1_detailed,
    add_chapter2_detailed,
    add_chapter3_detailed
)
from report_chapters_4_6 import (
    add_chapter4_detailed,
    add_chapter5_detailed,
    add_chapter6_detailed,
    add_references_detailed,
    add_acknowledgments
)


def create_detailed_report():
    """创建详细版报告"""
    print("开始生成详细版毕业综合实践报告...")
    
    doc = Document()
    
    # 页面设置
    section = doc.sections[0]
    section.page_height = Cm(29.7)
    section.page_width = Cm(21)
    section.left_margin = Cm(3)
    section.right_margin = Cm(2.5)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    
    # 默认样式
    style = doc.styles['Normal']
    style.font.name = '宋体'
    style._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    style.font.size = Pt(12)
    style.paragraph_format.line_spacing = 1.5
    
    print("添加封面...")
    add_cover(doc)
    
    print("添加摘要...")
    add_abstract(doc)
    
    print("添加目录...")
    add_toc(doc)
    
    print("添加第一章...")
    add_chapter1_detailed(doc)
    
    print("添加第二章...")
    add_chapter2_detailed(doc)
    
    print("添加第三章...")
    add_chapter3_detailed(doc)
    
    print("添加第四章...")
    add_chapter4_detailed(doc)
    
    print("添加第五章...")
    add_chapter5_detailed(doc)
    
    print("添加第六章...")
    add_chapter6_detailed(doc)
    
    print("添加参考文献...")
    add_references_detailed(doc)
    
    print("添加致谢...")
    add_acknowledgments(doc)
    
    # 保存
    output_path = 'c:/Users/jion/OneDrive/桌面/AR实体书阅读助手/AR实体书阅读助手毕业综合实践报告（详细版）.docx'
    doc.save(output_path)
    print(f'✅ 详细版报告已生成: {output_path}')
    print(f'报告字数约: {估算字数(doc)}字')


def add_cover(doc):
    """添加封面"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('广东职业技术学院')
    r.font.size = Pt(22)
    r.font.bold = True
    r.font.name = '宋体'
    r._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    r = p.add_run('毕业综合实践报告')
    r.font.size = Pt(30)
    r.font.bold = True
    r.font.name = '黑体'
    r._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
    
    doc.add_paragraph()
    doc.add_paragraph()
    
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(24)
    r = p.add_run('题目：基于AR与AI技术的实体书阅读助手设计与实现')
    r.font.size = Pt(16)
    r.font.name = '宋体'
    r._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    
    doc.add_paragraph()
    doc.add_paragraph()
    
    # 信息表格
    table = doc.add_table(rows=6, cols=2)
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    data = [
        ('类型：', '设计'),
        ('专业：', '移动应用开发'),
        ('班级：', '移动232'),
        ('学生姓名：', '_________'),
        ('指导教师：', '_________'),
        ('完成时间：', '2025.12.1 - 2026.1.6')
    ]
    
    for i, (label, value) in enumerate(data):
        row = table.rows[i]
        row.cells[0].text = label
        row.cells[1].text = value
        for cell in row.cells:
            cell.paragraphs[0].runs[0].font.size = Pt(14)
    
    doc.add_page_break()


def add_abstract(doc):
    """添加摘要"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('摘  要')
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.name = '黑体'
    r._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
    
    abstract_text = """随着全球化进程的加快，英语作为国际通用语言，其重要性日益凸显。阅读英文原版书籍是提升英语水平、获取前沿知识最有效的途径之一。然而，对于广大非英语母语的学习者而言，实体书阅读往往面临着生词查询繁琐、长难句理解困难、阅读进度难以量化等痛点。传统的辅助工具（如纸质词典、手机词典App）虽然解决了部分问题，但频繁的目光切换和手动输入极大地打断了阅读的连贯性，导致"阅读心流"难以维持。

针对上述问题，本文设计并实现了一款基于增强现实（AR）理念与人工智能（AI）技术的"AR实体书阅读助手"。该系统采用前后端分离架构，移动端基于uni-app跨平台框架开发，实现了"拍照即所得"的自然交互体验；后端基于Python Flask微服务架构，集成了百度OCR（光学字符识别）、百度翻译API以及DeepSeek大语言模型（LLM）。

系统核心功能涵盖：(1)智能封面识别：通过相机扫描书籍封面，自动检索并展示图书元数据（作者、简介、评分）；(2)AR生词伴读：利用OCR技术毫秒级识别书页文字，支持"所指即所译"的单词查询和"原文/译文"一键切换；(3)AI深度解析：集成大语言模型，提供针对长难句的语法分析、背景知识讲解及启发式对话；(4)个性化学习闭环：基于用户ID实现多账号数据隔离，支持书摘收藏、读书笔记和阅读历史的云端同步，构建完整的学习数据流。

测试结果表明，该系统OCR识别准确率超过95%，AI响应首字延迟低于1秒，能够有效降低阅读门槛，显著提升用户的阅读效率和沉浸感，具有较好的应用前景和推广价值。"""
    
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0.74)
    r = p.add_run(abstract_text)
    r.font.size = Pt(12)
    r.font.name = '宋体'
    r._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0.74)
    r = p.add_run('关键词：')
    r.font.bold = True
    r.font.size = Pt(12)
    r.font.name = '宋体'
    r._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    r = p.add_run('uni-app；Python Flask；OCR；人工智能；大语言模型；辅助阅读')
    r.font.size = Pt(12)
    r.font.name = '宋体'
    r._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    
    doc.add_page_break()


def add_toc(doc):
    """添加目录"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('目  录')
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.name = '黑体'
    r._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
    
    doc.add_paragraph()
    
    toc_items = [
        ('摘要', 'I'),
        ('1 绪论', '1'),
        ('  1.1 项目背景', '1'),
        ('  1.2 痛点分析与项目意义', '2'),
        ('  1.3 国内外研究现状', '4'),
        ('  1.4 本文主要工作', '5'),
        ('2 需求分析', '7'),
        ('  2.1 用户角色与场景', '7'),
        ('  2.2 功能需求详解', '9'),
        ('  2.3 非功能需求', '12'),
        ('3 系统设计', '14'),
        ('  3.1 系统总体架构', '14'),
        ('  3.2 功能模块设计', '16'),
        ('  3.3 数据库设计', '18'),
        ('  3.4 API接口设计', '21'),
        ('4 系统实现', '24'),
        ('  4.1 开发环境与技术选型', '24'),
        ('  4.2 后端核心功能实现', '26'),
        ('  4.3 前端交互逻辑实现', '30'),
        ('  4.4 关键技术难点突破', '33'),
        ('5 系统测试', '36'),
        ('  5.1 测试环境', '36'),
        ('  5.2 功能测试用例', '37'),
        ('  5.3 性能与兼容性测试', '40'),
        ('6 总结与展望', '42'),
        ('  6.1 总结', '42'),
        ('  6.2 不足与展望', '43'),
        ('参考文献', '45'),
        ('致谢', '46')
    ]
    
    for item, page in toc_items:
        p = doc.add_paragraph()
        if item.startswith('  '):
            p.paragraph_format.left_indent = Cm(1)
            item = item.strip()
        r = p.add_run(f'{item}{"·" * 50}{page}')
        r.font.size = Pt(12)
        r.font.name = '宋体'
        r._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    
    doc.add_page_break()


def 估算字数(doc):
    """估算文档字数"""
    total = 0
    for para in doc.paragraphs:
        total += len(para.text)
    return total


if __name__ == '__main__':
    try:
        create_detailed_report()
    except Exception as e:
        print(f'❌ 生成报告时出错: {e}')
        import traceback
        traceback.print_exc()
