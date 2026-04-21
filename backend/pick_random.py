#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
随机诗词抽取 - 用于寻花令游戏
"""

import json
import random
import os

# 获取数据文件路径
DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'poetry_processed.json')

# 全局缓存
cache = None

def load_poems():
    """加载诗词数据"""
    global cache
    if cache is None:
        with open(DATA_PATH, 'r', encoding='utf-8') as f:
            cache = json.load(f)
    return cache

def is_wuyan(sentence):
    """判断是否为五言诗句（2个半句各5字）"""
    return (sentence['half_sentence_count'] == 2 and 
            all(hs['char_count'] == 5 for hs in sentence['half_sentences']))

def is_qiyan(sentence):
    """判断是否为七言诗句（2个半句各7字）"""
    return (sentence['half_sentence_count'] == 2 and 
            all(hs['char_count'] == 7 for hs in sentence['half_sentences']))

def _build_result(poem, sent, poem_type):
    """构建结果字典"""
    full_text = ''.join([hs['text'] for hs in sent['half_sentences']])
    # 过滤非汉字字符，只保留纯汉字
    full_text = ''.join([c for c in full_text if '\u4e00' <= c <= '\u9fa5'])
    return {
        "id": f"{poem['title']}_{full_text}",
        "type": poem_type,
        "title": poem['title'],
        "author": poem['author'],
        "dynasty": poem['dynasty'],
        "sentence": sent['full_sentence'],
        "answer": full_text,
        "length": len(full_text),
        "halves": [hs['text'] for hs in sent['half_sentences']]
    }

def _validate_result(result):
    """校验结果是否符合要求（10字或14字）"""
    if result is None:
        return False
    return result['length'] in (10, 14)

def pick_random_sentence():
    """随机抽取一句诗词（五言或七言），必须是10字或14字"""
    poems = load_poems()
    
    # 收集候选
    wuyan_candidates = []
    qiyan_candidates = []
    
    for poem in poems:
        for sent in poem['paragraphs']:
            if is_wuyan(sent):
                wuyan_candidates.append((poem, sent))
            elif is_qiyan(sent):
                qiyan_candidates.append((poem, sent))
    
    max_attempts = 100
    for _ in range(max_attempts):
        # 随机选择五言或七言
        if random.choice([True, False]) and wuyan_candidates:
            poem, sent = random.choice(wuyan_candidates)
            result = _build_result(poem, sent, "wuyan")
        elif qiyan_candidates:
            poem, sent = random.choice(qiyan_candidates)
            result = _build_result(poem, sent, "qiyan")
        else:
            return None
        
        # 校验，符合条件则返回
        if _validate_result(result):
            return result
    
    return None

def pick_wuyan():
    """随机抽取一句五言诗句，必须是10字"""
    poems = load_poems()
    candidates = []
    
    for poem in poems:
        for sent in poem['paragraphs']:
            if is_wuyan(sent):
                candidates.append((poem, sent))
    
    if not candidates:
        return None
    
    max_attempts = 100
    for _ in range(max_attempts):
        poem, sent = random.choice(candidates)
        result = _build_result(poem, sent, "wuyan")
        if result['length'] == 10:
            return result
    
    return None

def pick_qiyan():
    """随机抽取一句七言诗句，必须是14字"""
    poems = load_poems()
    candidates = []
    
    for poem in poems:
        for sent in poem['paragraphs']:
            if is_qiyan(sent):
                candidates.append((poem, sent))
    
    if not candidates:
        return None
    
    max_attempts = 100
    for _ in range(max_attempts):
        poem, sent = random.choice(candidates)
        result = _build_result(poem, sent, "qiyan")
        if result['length'] == 14:
            return result
    
    return None

if __name__ == "__main__":
    # 测试
    print("=" * 50)
    print("【随机抽取测试】")
    
    # 测试多次随机抽取，验证长度
    for i in range(5):
        result = pick_random_sentence()
        if result:
            print(f"\n第{i+1}次随机: {result['type']}, 长度={result['length']}")
            print(f"  答案: {result['answer']}")
            assert result['length'] in (10, 14), f"错误: 长度{result['length']}不在10或14"
    
    # 测试五言
    print("\n【五言测试】")
    wuyan = pick_wuyan()
    if wuyan:
        print(f"五言答案: {wuyan['answer']}, 长度={wuyan['length']}")
        assert wuyan['length'] == 10, f"错误: 五言长度不是10"
    
    # 测试七言
    print("\n【七言测试】")
    qiyan = pick_qiyan()
    if qiyan:
        print(f"七言答案: {qiyan['answer']}, 长度={qiyan['length']}")
        assert qiyan['length'] == 14, f"错误: 七言长度不是14"
    
    print("\n✓ 所有测试通过！")
