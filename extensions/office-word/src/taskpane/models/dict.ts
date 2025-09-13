// models/dict.ts

// 字典查询结果的接口
export interface DictItem {
  /** 数据来源，例如 "百度百科" */
  source: string;
  /** 是否错误 */
  isError: boolean;
  /** 具体内容 */
  content: string;
}

// mock 数据
export const mockDictResults: DictItem[] = [
  {
    source: "百度百科",
    isError: false,
    content:
      "计算机（computer）俗称电脑，是现代一种用于高速计算的电子计算机器，可以进行数值计算，又可以进行逻辑计算，还具有存储记忆功能。是能够按照程序运行，自动、高速处理海量数据的现代化智能电子设备。由硬件系统和软件系统所组成，没有安装任何软件的计算机称为裸机。可分为超级计算机、工业控制计算机、网络计算机、个人计算机、嵌入式计算机五类，较先进的计算机有生物计算机、光子计算机、量子计算机等。1944年，..."
  },
  {
    source: "有道词典",
    isError: false,
    content: "computer\n计算机；电脑；电子计算机；"
  },
  {
    source: "术语在线",
    isError: false,
    content: ""
  },
  {
    source: "联合国术语数据库",
    isError: false,
    content:
      "计算机：\n- 英文：computer\n- 定义：无须人为干预，根据数据完成算术和逻辑步骤程序的设备。\r\n注：本文所使用的“计算机”一词，可以指一计算机组，包括一部或多部计算机及其外围设备。\n\n主机计算机：\n- 英文：mainframe computer\n\n计算机算法：\n- 英文：computer algorithms\n\n计算机盲：\n- 英文：computer illiteracy\n\n计算机科：\n- 英文：Computer Section\n\n计算机取证：\n- 英文：computer forensics\n\n计算机安全：\n- 英文：computer security\n\n计算机中心：\n- 英文：Computer Centre\n\n计算机技能：\n- 英文：computer skills\n\n袖珍计算机：\n- 英文：minicomputer\n\n计算机网络：\n- 英文：computer networking\n\n计算机技术：\n- 英文：computer technology\n\n计算机排版：\n- 英文：computerized type-setting\n\n模拟计算机：\n- 英文：analog computer\n\n计算机网络：\n- 英文：computer network\n\n僵尸计算机：\n- 英文：zombie computer\n\n独立计算机：\n- 英文：stand-alone computer unit\n\n计算机运行：\n- 英文：computer run\n\n计算机安全：\n- 英文：safe computing\n\n计算机犯罪：\n- 英文：computer-related crime\n\n"
  }
];