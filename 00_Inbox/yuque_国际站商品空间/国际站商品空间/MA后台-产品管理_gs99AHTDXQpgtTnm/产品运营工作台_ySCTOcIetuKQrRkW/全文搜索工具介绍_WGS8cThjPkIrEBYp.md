# 全文搜索工具介绍

# 基本功能
1. <font style="color:rgb(51, 51, 51);">搜索结果包含国际站“审核通过状态下商品”（不包括小语种商品）和发布在全球e站上的商品，编辑后的商品将会延时30分钟左右展示在页面上</font>.
2. <font style="color:rgb(51, 51, 51);">如果输入的搜索词范围在商品的名称、关键词、自填属性、详细描述（暂不支持智能编辑）中，可以用全文搜索工具进行搜索。</font>

# 词组搜索功能
<font style="color:rgb(51, 51, 51);">注：搜索词在产品中实际带有特殊符号将无法搜出。搜索结果仅供参考</font>

+ 当多词搜索时（不含特殊符号，例如- /），搜索展示与多词匹配相符的商品列表，且多词的顺序不会完全一致，例如：
    -  搜索Electronic cigarette ：会搜索匹配到全文中含有 Electronic cigarette ，可能是 Electronic cigarette 或者是 Electronic XXXX cigarette 或者是 cigarette XXXX Electronic ，其中XXXX是其他文本。
+ 若搜索词中包含特殊符号，搜索的结果由特殊符号的性质决定：
    - 当特殊符号为分词符号时，会根据分词符号将多词拆开为单词进行搜索匹配：
        * 例如搜索Electronic-cigarette ：搜索结果是含单词 Electronic/cigarette/ Electronic- cigarette/Electronic XXXX cigarette/cigarette XXXX Electronic ，其中XXXX是其他文本。其中XXXX是其他文本。
    - 当特殊符号不是分词符号时，就会同不含特殊符号的多词搜索结果一致。
        * 例如搜索Electronic_cigarette ：搜索结果是含单词  



> 更新: 2022-11-07 18:12:46  
> 原文: <https://alibabaproduct.yuque.com/hf48q2/tomcfg/cfi1qy>