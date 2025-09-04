import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Copy, Eye, EyeOff, Download, ExternalLink, Coins } from 'lucide-react';
import useSound from '../hooks/useSound';

const ResultsTable = ({ results }) => {
  const [visiblePrivateKeys, setVisiblePrivateKeys] = useState(new Set());
  const [copiedItems, setCopiedItems] = useState(new Set());
  const { playClick, playSuccess } = useSound();

  const togglePrivateKeyVisibility = (index) => {
    playClick();
    const newVisible = new Set(visiblePrivateKeys);
    if (newVisible.has(index)) {
      newVisible.delete(index);
    } else {
      newVisible.add(index);
    }
    setVisiblePrivateKeys(newVisible);
  };

  const copyToClipboard = async (text, index, type) => {
    playClick();
    try {
      await navigator.clipboard.writeText(text);
      const newCopied = new Set(copiedItems);
      newCopied.add(`${index}-${type}`);
      setCopiedItems(newCopied);
      playSuccess();
      
      // Remove copied indicator after 2 seconds
      setTimeout(() => {
        setCopiedItems(prev => {
          const updated = new Set(prev);
          updated.delete(`${index}-${type}`);
          return updated;
        });
      }, 2000);
    } catch (err) {
      console.error('Failed to copy: ', err);
    }
  };

  const exportToCSV = () => {
    playClick();
    const headers = ['الوقت', 'الشبكة', 'العنوان', 'الرصيد', 'الرمز', 'المفتاح الخاص', 'عبارة الاسترداد'];
    const csvContent = [
      headers.join(','),
      ...results.map(result => [
        new Date(result.timestamp * 1000).toLocaleString('ar-EG'),
        result.network,
        result.address,
        result.balance,
        result.symbol,
        result.private_key,
        result.mnemonic
      ].join(','))
    ].join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    link.setAttribute('href', url);
    link.setAttribute('download', `hassan-core-results-${Date.now()}.csv`);
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    playSuccess();
  };

  const formatBalance = (balance, symbol) => {
    return `${balance.toFixed(8)} ${symbol}`;
  };

  const getNetworkColor = (network) => {
    const colors = {
      'Bitcoin': 'text-orange-400',
      'Ethereum': 'text-blue-400',
      'BSC': 'text-yellow-400',
      'Solana': 'text-purple-400',
      'Litecoin': 'text-gray-400',
      'Tron': 'text-red-400'
    };
    return colors[network] || 'text-green-400';
  };

  if (results.length === 0) {
    return (
      <motion.div
        className="holo-card p-8 rounded-lg text-center"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8 }}
      >
        <Coins className="mx-auto mb-4 text-green-400" size={64} />
        <h3 className="text-2xl font-bold text-green-400 mb-4 arabic-text">
          لا توجد نتائج إيجابية حتى الآن
        </h3>
        <p className="text-gray-400 mb-4">
          سيتم عرض النتائج هنا عند العثور على محافظ تحتوي على أرصدة
        </p>
        <div className="flex justify-center space-x-2">
          {[...Array(3)].map((_, i) => (
            <motion.div
              key={i}
              className="w-2 h-2 bg-green-400 rounded-full"
              animate={{ 
                scale: [1, 1.5, 1],
                opacity: [0.5, 1, 0.5]
              }}
              transition={{ 
                duration: 1.5,
                delay: i * 0.2,
                repeat: Infinity
              }}
            />
          ))}
        </div>
      </motion.div>
    );
  }

  return (
    <motion.div
      className="holo-card p-6 rounded-lg"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.8 }}
    >
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold text-green-400 arabic-text">
          النتائج الإيجابية ({results.length})
        </h2>
        <motion.button
          onClick={exportToCSV}
          className="neon-button-gold rounded-lg px-4 py-2 flex items-center space-x-2"
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
        >
          <Download size={16} />
          <span>تصدير CSV</span>
        </motion.button>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-green-400/30">
              <th className="text-right p-3 text-green-400 font-bold">الوقت</th>
              <th className="text-right p-3 text-green-400 font-bold">الشبكة</th>
              <th className="text-right p-3 text-green-400 font-bold">العنوان</th>
              <th className="text-right p-3 text-green-400 font-bold">الرصيد</th>
              <th className="text-right p-3 text-green-400 font-bold">المفتاح الخاص</th>
              <th className="text-right p-3 text-green-400 font-bold">عبارة الاسترداد</th>
              <th className="text-right p-3 text-green-400 font-bold">إجراءات</th>
            </tr>
          </thead>
          <tbody>
            <AnimatePresence>
              {results.map((result, index) => (
                <motion.tr
                  key={index}
                  className="border-b border-green-400/10 hover:bg-green-400/5 transition-colors"
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: 20 }}
                  transition={{ duration: 0.5, delay: index * 0.1 }}
                >
                  {/* Time */}
                  <td className="p-3 text-white font-mono text-xs">
                    {new Date(result.timestamp * 1000).toLocaleString('ar-EG')}
                  </td>

                  {/* Network */}
                  <td className="p-3">
                    <span className={`font-bold ${getNetworkColor(result.network)}`}>
                      {result.network}
                    </span>
                  </td>

                  {/* Address */}
                  <td className="p-3">
                    <div className="flex items-center space-x-2">
                      <span className="text-green-400 font-mono text-xs">
                        {result.address.substring(0, 10)}...{result.address.substring(-6)}
                      </span>
                      <motion.button
                        onClick={() => copyToClipboard(result.address, index, 'address')}
                        className="text-gray-400 hover:text-green-400 transition-colors"
                        whileHover={{ scale: 1.1 }}
                        whileTap={{ scale: 0.9 }}
                      >
                        <Copy size={12} />
                      </motion.button>
                      {copiedItems.has(`${index}-address`) && (
                        <motion.span
                          className="text-green-400 text-xs"
                          initial={{ opacity: 0, scale: 0.8 }}
                          animate={{ opacity: 1, scale: 1 }}
                          exit={{ opacity: 0, scale: 0.8 }}
                        >
                          تم النسخ!
                        </motion.span>
                      )}
                    </div>
                  </td>

                  {/* Balance */}
                  <td className="p-3">
                    <span className="text-yellow-400 font-bold">
                      {formatBalance(result.balance, result.symbol)}
                    </span>
                  </td>

                  {/* Private Key */}
                  <td className="p-3">
                    <div className="flex items-center space-x-2">
                      <span className="text-green-400 font-mono text-xs">
                        {visiblePrivateKeys.has(index) 
                          ? result.private_key 
                          : '•'.repeat(20)
                        }
                      </span>
                      <motion.button
                        onClick={() => togglePrivateKeyVisibility(index)}
                        className="text-gray-400 hover:text-green-400 transition-colors"
                        whileHover={{ scale: 1.1 }}
                        whileTap={{ scale: 0.9 }}
                      >
                        {visiblePrivateKeys.has(index) ? <EyeOff size={12} /> : <Eye size={12} />}
                      </motion.button>
                      <motion.button
                        onClick={() => copyToClipboard(result.private_key, index, 'private_key')}
                        className="text-gray-400 hover:text-green-400 transition-colors"
                        whileHover={{ scale: 1.1 }}
                        whileTap={{ scale: 0.9 }}
                      >
                        <Copy size={12} />
                      </motion.button>
                      {copiedItems.has(`${index}-private_key`) && (
                        <motion.span
                          className="text-green-400 text-xs"
                          initial={{ opacity: 0, scale: 0.8 }}
                          animate={{ opacity: 1, scale: 1 }}
                          exit={{ opacity: 0, scale: 0.8 }}
                        >
                          تم النسخ!
                        </motion.span>
                      )}
                    </div>
                  </td>

                  {/* Mnemonic */}
                  <td className="p-3">
                    <div className="flex items-center space-x-2">
                      <span className="text-green-400 font-mono text-xs">
                        {result.mnemonic.split(' ').slice(0, 3).join(' ')}...
                      </span>
                      <motion.button
                        onClick={() => copyToClipboard(result.mnemonic, index, 'mnemonic')}
                        className="text-gray-400 hover:text-green-400 transition-colors"
                        whileHover={{ scale: 1.1 }}
                        whileTap={{ scale: 0.9 }}
                      >
                        <Copy size={12} />
                      </motion.button>
                      {copiedItems.has(`${index}-mnemonic`) && (
                        <motion.span
                          className="text-green-400 text-xs"
                          initial={{ opacity: 0, scale: 0.8 }}
                          animate={{ opacity: 1, scale: 1 }}
                          exit={{ opacity: 0, scale: 0.8 }}
                        >
                          تم النسخ!
                        </motion.span>
                      )}
                    </div>
                  </td>

                  {/* Actions */}
                  <td className="p-3">
                    <motion.button
                      onClick={() => window.open(`https://blockchair.com/${result.network.toLowerCase()}/address/${result.address}`, '_blank')}
                      className="text-gray-400 hover:text-yellow-400 transition-colors"
                      whileHover={{ scale: 1.1 }}
                      whileTap={{ scale: 0.9 }}
                    >
                      <ExternalLink size={12} />
                    </motion.button>
                  </td>
                </motion.tr>
              ))}
            </AnimatePresence>
          </tbody>
        </table>
      </div>

      {/* Summary Stats */}
      <motion.div
        className="mt-6 grid grid-cols-1 md:grid-cols-3 gap-4"
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.3 }}
      >
        <div className="text-center p-4 border border-green-400/30 rounded-lg">
          <div className="text-sm text-green-400 mb-1">إجمالي النتائج</div>
          <div className="text-2xl font-bold text-white">{results.length}</div>
        </div>
        
        <div className="text-center p-4 border border-yellow-400/30 rounded-lg">
          <div className="text-sm text-green-400 mb-1">إجمالي القيمة (BTC)</div>
          <div className="text-2xl font-bold text-yellow-400">
            {results
              .filter(r => r.symbol === 'BTC')
              .reduce((sum, r) => sum + r.balance, 0)
              .toFixed(8)}
          </div>
        </div>
        
        <div className="text-center p-4 border border-blue-400/30 rounded-lg">
          <div className="text-sm text-green-400 mb-1">إجمالي القيمة (ETH)</div>
          <div className="text-2xl font-bold text-blue-400">
            {results
              .filter(r => r.symbol === 'ETH')
              .reduce((sum, r) => sum + r.balance, 0)
              .toFixed(8)}
          </div>
        </div>
      </motion.div>
    </motion.div>
  );
};

export default ResultsTable;

