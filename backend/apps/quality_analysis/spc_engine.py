"""
SPC统计过程控制引擎
"""
import numpy as np
from scipy import stats


class SPCEngine:
    """SPC计算引擎"""
    
    @staticmethod
    def calculate_cpk(values, usl, lsl):
        """
        计算CPK(过程能力指数)
        :param values: 测量值列表
        :param usl: 规格上限
        :param lsl: 规格下限
        :return: CPK, CPU, CPL
        """
        if not values or len(values) < 2:
            return None, None, None
        
        mean = np.mean(values)
        std = np.std(values, ddof=1)
        
        if std == 0:
            return None, None, None
        
        cpu = (usl - mean) / (3 * std)
        cpl = (mean - lsl) / (3 * std)
        cpk = min(cpu, cpl)
        
        return round(cpk, 3), round(cpu, 3), round(cpl, 3)
    
    @staticmethod
    def calculate_control_limits(values):
        """
        计算控制图上下限(X-bar图)
        :param values: 测量值列表
        :return: UCL, CL, LCL
        """
        if not values or len(values) < 2:
            return None, None, None
        
        mean = np.mean(values)
        std = np.std(values, ddof=1)
        n = len(values)
        
        # 3-sigma控制限
        ucl = mean + 3 * std
        cl = mean
        lcl = mean - 3 * std
        
        return round(ucl, 3), round(cl, 3), round(lcl, 3)
    
    @staticmethod
    def detect_western_electric_violations(values, ucl, lcl, mean):
        """
        检测Western Electric规则违规
        :param values: 测量值列表
        :param ucl: 控制上限
        :param lcl: 控制下限
        :param mean: 中心线
        :return: 违规列表
        """
        violations = []
        
        if not values or ucl is None:
            return violations
        
        sigma = (ucl - mean) / 3
        
        # 规则1: 任何点超出3-sigma控制限
        for i, val in enumerate(values):
            if val > ucl or val < lcl:
                violations.append({
                    'rule': 'Rule 1',
                    'description': '点超出控制限',
                    'index': i,
                    'value': val
                })
        
        # 规则2: 连续9点在中心线同一侧
        consecutive_above = 0
        consecutive_below = 0
        for i, val in enumerate(values):
            if val > mean:
                consecutive_above += 1
                consecutive_below = 0
            elif val < mean:
                consecutive_below += 1
                consecutive_above = 0
            else:
                consecutive_above = 0
                consecutive_below = 0
            
            if consecutive_above >= 9 or consecutive_below >= 9:
                violations.append({
                    'rule': 'Rule 2',
                    'description': '连续9点在中心线同一侧',
                    'index': i,
                    'value': val
                })
                consecutive_above = 0
                consecutive_below = 0
        
        return violations
    
    @staticmethod
    def calculate_histogram_data(values, bins=20):
        """
        计算直方图数据
        :param values: 测量值列表
        :param bins: 分组数
        :return: 直方图数据
        """
        if not values:
            return None
        
        hist, bin_edges = np.histogram(values, bins=bins)
        
        # 计算正态分布曲线
        mean = np.mean(values)
        std = np.std(values)
        
        x_range = np.linspace(min(values), max(values), 100)
        normal_dist = stats.norm.pdf(x_range, mean, std) * len(values) * (bin_edges[1] - bin_edges[0])
        
        return {
            'histogram': hist.tolist(),
            'bin_edges': bin_edges.tolist(),
            'normal_curve': {
                'x': x_range.tolist(),
                'y': normal_dist.tolist()
            },
            'mean': round(mean, 3),
            'std': round(std, 3)
        }
