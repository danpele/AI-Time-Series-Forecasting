r"""
ch12_common.py -- shared helpers of the Chapter 12 generators (lecture and seminar), AITS
========================================================================================
Numbers from Quantlets/Ch_12/ch12_numbers.json (generate_all_charts.py) and sem12_results.json (seminar12.py); the
clickable citations of Chapter 12 (DOIs checked against Crossref on 12 December 2026: the title of each record matches;
arXiv abstract pages, PMLR, Hugging Face, Amazon Science, Anthropic, modelcontextprotocol.io and OpenAI pages answer
HTTP 200 with the stated title).
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from aits_build import ROOT   # noqa: E402

QL = os.path.join(ROOT, 'Quantlets', 'Ch_12')
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
          'November', 'December']


def date(s):
    """'2026-11-12' -> 12 November 2026."""
    y, m, d = s[:10].split('-')
    return f'{int(d)} {MONTHS[int(m) - 1]} {y}'


def load(name='ch12_numbers.json'):
    with open(os.path.join(QL, name)) as f:
        return json.load(f)


D_ = 'https://doi.org/'
HF = 'https://huggingface.co/'
AX = 'https://arxiv.org/abs/'
# key: (doi or url, label in the text, bibliography entry)
R = {
    'Ahamed': (AX + '2605.08625', 'Ahamed et al.\\ (2026)',
               r'Ahamed, M. A., Parmar, M., Goyal, P., Li, C.-L., Cheng, Q., Pfister, T., \& Yoon, J. (2026). STRIDE: Reasoning-aware training for time series forecasting. arXiv:2605.08625.'),
    'AmazonBlog': ('https://www.amazon.science/blog/introducing-chronos-3-steering-forecasts-with-natural-language',
                   'Amazon Science (2026)',
                   r'Amazon Science (2026, 4 December). Introducing Chronos-3: Steering forecasts with natural language [Blog post]. The Chronos team, Amazon.'),
    'AmazonCard': (HF + 'amazon/chronos-3-base', 'the Chronos-3 model card (2026)',
                   r'Amazon Web Services (2026). Chronos-3 (tiny, mini, small, base, large): model cards and weights [Software]. Hugging Face, amazon/chronos-3-base. Apache 2.0.'),
    'AnsariB': (AX + '2510.15821', 'Ansari et al.\\ (2025)',
                r'Ansari, A. F., Shchur, O., K\"uken, J., Auer, A., Han, B., Mercado, P., Rangapuram, S. S., Shen, H., Stella, L., Zhang, X., et al.\ (2025). Chronos-2: From univariate to universal forecasting. arXiv:2510.15821.'),
    'Anthropic': ('https://www.anthropic.com/news/model-context-protocol', 'Anthropic (2024)',
                  r'Anthropic (2024, 25 November). Introducing the Model Context Protocol [Announcement]. Anthropic.'),
    'MCPspec': ('https://modelcontextprotocol.io/specification', 'the MCP specification (2026)',
                r'Model Context Protocol (2026). Specification, version 2026-07-28 [Standard]. modelcontextprotocol.io.'),
    'ChenTee': (AX + '2609.40265', 'Chen et al.\\ (2026)',
                r'Chen, T., Stoffregen, T., Xu, M., Kaar, T., Maritsch, M., Pompei, G., Zumarraga, N., Jakob, R., Schmiedmayer, P., Langer, P., et al.\ (2026). OpenTSLM TeeMoE: A unified time-series language model for forecasting, contextual prediction, and reasoning. arXiv:2609.40265.'),
    'ChenSurvey': (AX + '2608.26226', 'Chen et al.\\ (2026b)',
                   r'Chen, Y., Qin, X., Liu, C., Wu, L., Samia, N. I., \& Ding, K. (2026). LLM agents for time-series: A survey. arXiv:2608.26226.'),
    'DMar': ('10.1080/07350015.1995.10524599', 'Diebold and Mariano (1995)',
             r'Diebold, F. X., \& Mariano, R. S. (1995). Comparing predictive accuracy. \textit{Journal of Business \& Economic Statistics}, 13(3), 253--263.'),
    'Gneiting': ('10.1198/016214506000001437', 'Gneiting and Raftery (2007)',
                 r'Gneiting, T., \& Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. \textit{Journal of the American Statistical Association}, 102(477), 359--378.'),
    'Gruver': ('10.52202/075280-0861', 'Gruver et al.\\ (2023)',
               r'Gruver, N., Finzi, M., Qiu, S., \& Wilson, A. G. (2023). Large language models are zero-shot time series forecasters. \textit{Advances in Neural Information Processing Systems}, 36, 19622--19635.'),
    'Guo': ('10.1038/s41586-025-09422-z', 'Guo et al.\\ (2025)',
            r'Guo, D., Yang, D., Zhang, H., Song, J., Wang, P., Zhu, Q., Xu, R., Zhang, R., Ma, S., Bi, X., et al.\ (2025). DeepSeek-R1 incentivizes reasoning in LLMs through reinforcement learning. \textit{Nature}, 645, 633--638.'),
    'HLN': ('10.1016/S0169-2070(96)00719-4', 'Harvey, Leybourne and Newbold (1997)',
            r'Harvey, D., Leybourne, S., \& Newbold, P. (1997). Testing the equality of prediction mean squared errors. \textit{International Journal of Forecasting}, 13(2), 281--291.'),
    'HKoehler': ('10.1016/j.ijforecast.2006.03.001', 'Hyndman and Koehler (2006)',
                 r'Hyndman, R. J., \& Koehler, A. B. (2006). Another look at measures of forecast accuracy. \textit{International Journal of Forecasting}, 22(4), 679--688.'),
    'Hu': (AX + '2106.09685', 'Hu et al.\\ (2022)',
           r'Hu, E. J., Shen, Y., Wallis, P., Allen-Zhu, Z., Li, Y., Wang, S., Wang, L., \& Chen, W. (2022). LoRA: Low-rank adaptation of large language models. \textit{International Conference on Learning Representations}. arXiv:2106.09685.'),
    'Jin': (AX + '2310.01728', 'Jin et al.\\ (2024)',
            r'Jin, M., Wang, S., Ma, L., Chu, Z., Zhang, J. Y., Shi, X., Chen, P.-Y., Liang, Y., Li, Y.-F., Pan, S., \& Wen, Q. (2024). Time-LLM: Time series forecasting by reprogramming large language models. \textit{International Conference on Learning Representations}. arXiv:2310.01728.'),
    'JinPos': ('https://proceedings.mlr.press/v235/jin24i.html', 'Jin et al.\\ (2024b)',
               r'Jin, M., Zhang, Y., Chen, W., Zhang, K., Liang, Y., Yang, B., Wang, J., Pan, S., \& Wen, Q. (2024). Position: What can large language models tell us about time series analysis. \textit{Proceedings of the 41st International Conference on Machine Learning}, PMLR 235, 22260--22276.'),
    'Labour': ('https://legislatie.just.ro/Public/DetaliiDocument/128647', 'Parliament of Romania (2011)',
               r'Parliament of Romania (2011). Law no.\ 53/2003, the Labour Code, republished, art.\ 139: public holidays [Law]. Monitorul Oficial, Part I, no.\ 345.'),
    'Langer': (AX + '2510.02410', 'Langer et al.\\ (2025)',
               r'Langer, P., Kaar, T., Rosenblattl, M., Xu, M. A., Chow, W., Maritsch, M., Jakob, R., Wang, N., Liu, J., Verma, A., et al.\ (2025). OpenTSLM: Time-series language models for reasoning over multivariate medical text- and time-series data. arXiv:2510.02410.'),
    'LiTC': (AX + '2606.05404', 'Li et al.\\ (2026)',
             r'Li, Z., Jin, K., Bei, Y., Zou, J., Kumar, A., Ning, X., Zhao, Y., Ai, M., Jing, B., Tong, H., et al.\ (2026). Harnessing generalist agents for contextualized time series. arXiv:2606.05404.'),
    'LiuPT': (AX + '2605.29401', 'Liu et al.\\ (2026)',
              r'Liu, H., Zhou, Y., Sen, R., Prakash, B. A., \& Das, A. (2026). Rethinking post-training recipes for multimodal time-series forecasting. arXiv:2605.29401.'),
    'LiuMMD': ('10.52202/079017-2476', 'Liu et al.\\ (2024)',
               r'Liu, H., Xu, S., Zhao, Z., Kong, L., Kamarthi, H., Sasanur, A. B., Sharma, M., Cui, J., Wen, Q., Zhang, C., \& Prakash, B. A. (2024). Time-MMD: Multi-domain multimodal dataset for time series analysis. \textit{Advances in Neural Information Processing Systems}, 37, 77888--77933.'),
    'Merrill': ('10.18653/v1/2024.findings-emnlp.201', 'Merrill et al.\\ (2024)',
                r'Merrill, M. A., Tan, M., Gupta, V., Hartvigsen, T., \& Althoff, T. (2024). Language models still struggle to zero-shot reason about time series. \textit{Findings of the Association for Computational Linguistics: EMNLP 2024}, 3512--3533.'),
    'Nie': (AX + '2211.14730', 'Nie et al.\\ (2023)',
            r'Nie, Y., Nguyen, N. H., Sinthong, P., \& Kalagnanam, J. (2023). A time series is worth 64 words: Long-term forecasting with transformers. \textit{International Conference on Learning Representations}. arXiv:2211.14730.'),
    'Pan': (AX + '2604.27840', 'Pan et al.\\ (2026)',
            r'Pan, B., Cheng, M., Tao, X., Liu, Z., Yu, S., Wu, Y., Liu, Q., Lian, D., \& Chen, E. (2026). CastFlow: Bridging evidence acquisition and accurate prediction in agentic time series forecasting. arXiv:2604.27840.'),
    'Qwen': (AX + '2505.09388', 'Yang et al.\\ (2025)',
             r'Yang, A., Li, A., Yang, B., Zhang, B., Hui, B., Zheng, B., Yu, B., Gao, C., Huang, C., Lv, C., et al.\ (2025). Qwen3 technical report. arXiv:2505.09388.'),
    'Radford': ('https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf',
                'Radford et al.\\ (2019)',
                r'Radford, A., Wu, J., Child, R., Luan, D., Amodei, D., \& Sutskever, I. (2019). Language models are unsupervised multitask learners [Technical report]. OpenAI.'),
    'Schick': ('10.52202/075280-2997', 'Schick et al.\\ (2023)',
               r'Schick, T., Dwivedi-Yu, J., Dess\`i, R., Raileanu, R., Lomeli, M., Hambro, E., Zettlemoyer, L., Cancedda, N., \& Scialom, T. (2023). Toolformer: Language models can teach themselves to use tools. \textit{Advances in Neural Information Processing Systems}, 36, 68539--68551.'),
    'Shannon': ('10.1002/j.1538-7305.1951.tb01366.x', 'Shannon (1951)',
                r'Shannon, C. E. (1951). Prediction and entropy of printed English. \textit{Bell System Technical Journal}, 30(1), 50--64.'),
    'Shao': (AX + '2402.03300', 'Shao et al.\\ (2024)',
             r'Shao, Z., Wang, P., Zhu, Q., Xu, R., Song, J., Bi, X., Zhang, H., Zhang, M., Li, Y. K., Wu, Y., \& Guo, D. (2024). DeepSeekMath: Pushing the limits of mathematical reasoning in open language models. arXiv:2402.03300.'),
    'Tan': ('10.52202/079017-1922', 'Tan et al.\\ (2024)',
            r'Tan, M., Merrill, M. A., Gupta, V., Althoff, T., \& Hartvigsen, T. (2024). Are language models actually useful for time series forecasting? \textit{Advances in Neural Information Processing Systems}, 37, 60162--60191.'),
    'Wei': ('10.52202/068431-1800', 'Wei et al.\\ (2022)',
            r'Wei, J., Wang, X., Schuurmans, D., Bosma, M., Ichter, B., Xia, F., Chi, E., Le, Q., \& Zhou, D. (2022). Chain-of-thought prompting elicits reasoning in large language models. \textit{Advances in Neural Information Processing Systems}, 35, 24824--24837.'),
    'WikiRO': ('https://en.wikipedia.org/w/index.php?oldid=1317077720',
               'Wikipedia (2025)',
               r'Wikipedia contributors (2025, 16 October). Public holidays in Romania [Encyclopaedia entry, revision 1317077720]. Wikipedia. CC BY-SA 4.0.'),
    'Williams': ('https://proceedings.mlr.press/v267/williams25a.html', 'Williams et al.\\ (2025)',
                 r'Williams, A. R., Ashok, A., Marcotte, \'E., Zantedeschi, V., Subramanian, J., Riachi, R., Requeima, J., Lacoste, A., Rish, I., Chapados, N., \& Drouin, A. (2025). Context is key: A benchmark for forecasting with essential textual information. \textit{Proceedings of the 42nd International Conference on Machine Learning}, PMLR 267, 66887--66944.'),
    'Xie': ('10.14778/3742728.3742735', 'Xie et al.\\ (2025)',
            r'Xie, Z., Li, Z., He, X., Xu, L., Wen, X., Zhang, T., Chen, J., Shi, R., \& Pei, D. (2025). ChatTS: Aligning time series with LLMs via synthetic data for enhanced understanding and reasoning. \textit{Proceedings of the VLDB Endowment}, 18(8), 2385--2398.'),
    'Xue': ('10.1109/TKDE.2023.3342137', 'Xue and Salim (2024)',
            r'Xue, H., \& Salim, F. D. (2024). PromptCast: A new prompt-based learning paradigm for time series forecasting. \textit{IEEE Transactions on Knowledge and Data Engineering}, 36(11), 6851--6864.'),
    'Yao': (AX + '2210.03629', 'Yao et al.\\ (2023)',
            r'Yao, S., Zhao, J., Yu, D., Du, N., Shafran, I., Narasimhan, K., \& Cao, Y. (2023). ReAct: Synergizing reasoning and acting in language models. \textit{International Conference on Learning Representations}. arXiv:2210.03629.'),
    'ZhaoTSS': (AX + '2510.01538', 'Zhao et al.\\ (2025)',
                r'Zhao, H., Zhang, X., Wei, J., Xu, Y., He, Y., Sun, S., \& You, C. (2025). TimeSeriesScientist: A general-purpose AI agent for time series analysis. arXiv:2510.01538.'),
    'ZhouI': ('10.1609/aaai.v35i12.17325', 'Zhou et al.\\ (2021)',
              r'Zhou, H., Zhang, S., Peng, J., Zhang, S., Li, J., Xiong, H., \& Zhang, W. (2021). Informer: Beyond efficient transformer for long sequence time-series forecasting. \textit{Proceedings of the AAAI Conference on Artificial Intelligence}, 35(12), 11106--11115.'),
    'ZhouO': ('10.52202/075280-1877', 'Zhou et al.\\ (2023)',
              r'Zhou, T., Niu, P., Wang, X., Sun, L., \& Jin, R. (2023). One fits all: Power general time series analysis by pretrained LM. \textit{Advances in Neural Information Processing Systems}, 36, 43322--43355.'),
    'ZhouR': (AX + '2506.10630', 'Zhou et al.\\ (2025)',
              r'Zhou, Y., Luo, Y., Cheng, M., Liu, Q., Wang, J., Wang, D., \& Chen, E. (2025). Time series forecasting via reasoning: A slow-thinking approach with reinforcement fine-tuned LLMs. arXiv:2506.10630.'),
}

C = 'https://commons.wikimedia.org/wiki/File:'
PH = {   # file, Commons page, credit (licences checked with the Wikimedia Commons API; photos/CREDITS.md)
    'shannon': ('ch12_shannon.jpg', C + 'ClaudeShannon_MFO3807.jpg',
                'Photo: Konrad Jacobs; CC BY-SA 2.0 de; Wikimedia Commons'),
    'parade': ('ch12_parade.jpg', C + '1-5_CAV_attend_Unification_Day_parade_in_Romania_(5947009).jpg',
               'Photo: U.S. Army, Pfc.\\ Michael Ybarra (2019); public domain; Wikimedia Commons'),
    'newspapers': ('ch12_newspapers.jpg', C + 'A_stack_of_newspapers.jpg',
                   'Photo: Daniel R.\\ Blume (2007); CC BY-SA 2.0; Wikimedia Commons'),
    'simon': ('ch12_newell_simon.jpg', C + 'Herbert_A._Simon_and_Allen_Newell_Chess_Match.jpg',
              'Photo: author not stated (1958); public domain; Wikimedia Commons'),
    'amazon': ('ch10_amazon.jpg', C + 'Amazon_Spheres_from_6th_Avenue,_April_2020.jpg',
               'Photo: SounderBruce (2020); CC BY-SA 4.0; Wikimedia Commons'),
}


def url(v):
    return v if v.startswith('http') else D_ + v


def refs():
    return ''.join(f'\\newcommand{{\\ref{k}}}{{\\href{{{url(v[0])}}}{{{v[1]}}}}}\n' for k, v in R.items())


def bib(keys=None):
    """Bibliography entries (clickable), alphabetical by entry text."""
    out = []
    for k, (u, _, e) in R.items():
        if keys is not None and k not in keys:
            continue
        out.append(e + f' \\href{{{url(u)}}}{{{"doi:" + u.replace("_", chr(92) + "_") if not u.startswith("http") else "link"}}}')
    return sorted(out, key=lambda s: s.replace('\\', '').lower())
