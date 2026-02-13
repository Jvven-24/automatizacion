import { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  X, Check, AlertTriangle, Trash2, Search,
  ChevronRight, ZoomIn, Info, Loader2
} from 'lucide-react';

const Toast = ({ message, onClose }) => (
  <motion.div
    initial={{ x: 100, opacity: 0 }}
    animate={{ x: 0, opacity: 1 }}
    exit={{ x: 100, opacity: 0 }}
    className="flex items-center w-full max-w-sm p-4 bg-white/10 backdrop-blur-md rounded-lg shadow-lg border-l-4 border-green-500 mb-3 pointer-events-auto"
  >
    <div className="inline-flex items-center justify-center flex-shrink-0 w-8 h-8 text-green-400 bg-green-900/50 rounded-lg">
      <Check size={18} />
    </div>
    <div className="ml-3 text-sm font-medium text-white">{message}</div>
    <button onClick={onClose} className="ml-auto -mx-1.5 -my-1.5 bg-transparent text-gray-400 hover:text-white rounded-lg p-1.5 inline-flex items-center justify-center h-8 w-8">
      <X size={14} />
    </button>
  </motion.div>
);

const QualityBadge = ({ status, reason }) => {
  let color = "bg-gray-500/50 text-gray-300";
  let text = "PENDIENTE";
  let icon = <Loader2 size={10} className="animate-spin mr-1" />;

  if (status === 'OK') {
    color = "bg-green-500/80 text-white shadow-[0_0_10px_rgba(34,197,94,0.4)]";
    text = "CALIDAD OK";
    icon = <Check size={12} className="mr-1" />;
  } else if (status === 'WARNING') {
    color = "bg-yellow-500/80 text-white shadow-[0_0_10px_rgba(234,179,8,0.4)]";
    text = "REVISAR";
    icon = <AlertTriangle size={12} className="mr-1" />;
  } else if (status === 'REJECTED') {
    color = "bg-red-500/80 text-white shadow-[0_0_10px_rgba(239,68,68,0.4)]";
    text = "RECHAZADO";
    icon = <X size={12} className="mr-1" />;
  }

  return (
    <div className={`flex items-center px-2 py-1 rounded-full text-[10px] font-bold ${color} backdrop-blur-md border border-white/10 transition-all duration-300 hover:scale-105 cursor-help`} title={reason}>
      {icon}
      {text}
    </div>
  );
};

// Details Modal
const ProductModal = ({ product, isOpen, onClose }) => {
  if (!product) return null;

  return (
    <AnimatePresence>
      {isOpen && (
        <>
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="fixed inset-0 bg-black/80 backdrop-blur-sm z-[60]"
          />
          <motion.div
            initial={{ opacity: 0, scale: 0.95, y: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.95, y: 20 }}
            className="fixed inset-0 m-auto max-w-5xl h-[85vh] bg-[#0f0f11] border border-white/10 rounded-3xl shadow-2xl z-[70] overflow-hidden flex flex-col md:flex-row"
          >
            {/* Image Side */}
            <div className="md:w-1/2 bg-gradient-to-br from-gray-900 to-black p-8 flex items-center justify-center relative group overflow-hidden">
              {/* Mesh Gradient Background */}
              <div className="absolute top-0 right-0 w-64 h-64 bg-purple-600/20 rounded-full blur-[80px]" />
              <div className="absolute bottom-0 left-0 w-64 h-64 bg-cyan-600/20 rounded-full blur-[80px]" />

              {product.hasImage ? (
                <motion.img
                  initial={{ scale: 0.8, opacity: 0 }}
                  animate={{ scale: 1, opacity: 1 }}
                  transition={{ delay: 0.2 }}
                  src={product.image}
                  className="max-h-full max-w-full object-contain drop-shadow-2xl z-10 cursor-zoom-in hover:scale-105 transition-transform duration-500"
                  alt={product.description}
                />
              ) : (
                <div className="text-center">
                  <div className="w-24 h-24 rounded-full border border-white/10 flex items-center justify-center mx-auto mb-4 bg-white/5 animate-pulse">
                    <Search size={32} className="text-gray-500" />
                  </div>
                  <p className="text-gray-500 font-mono text-sm">Buscando imagen de alta calidad...</p>
                </div>
              )}

              <div className="absolute top-6 left-6 z-20">
                <QualityBadge status={product.quality} reason={product.qualityReason} />
              </div>
            </div>

            {/* Details Side */}
            <div className="md:w-1/2 p-8 md:p-12 flex flex-col relative bg-[#0f0f11]">
              <button onClick={onClose} className="absolute top-6 right-6 p-2 rounded-full bg-white/5 hover:bg-white/10 text-gray-400 hover:text-white transition-colors">
                <X size={24} />
              </button>

              <div className="flex-1">
                <div className="mb-2 flex items-center gap-3">
                  <span className="px-3 py-1 rounded-full text-xs font-bold bg-purple-500/10 text-purple-400 border border-purple-500/20 uppercase tracking-widest">
                    {product.tag || 'PRODUCTO'}
                  </span>
                  <span className="text-xs font-mono text-gray-500">SKU: {product.sku}</span>
                </div>

                <h2 className="text-3xl md:text-4xl font-bold text-white leading-tight mb-6">
                  {product.description}
                </h2>

                {/* Simulated Specs */}
                <div className="space-y-6">
                  <div className="p-4 rounded-xl bg-white/5 border border-white/5">
                    <h3 className="text-sm uppercase tracking-wider text-gray-500 mb-3 flex items-center">
                      <Info size={14} className="mr-2" />
                      Detalles Técnicos
                    </h3>
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <div className="text-xs text-gray-500 mb-1">Marca</div>
                        <div className="text-lg font-medium text-white">{product.description.split(' ')[1] || 'N/A'}</div>
                      </div>
                      <div>
                        <div className="text-xs text-gray-500 mb-1">Modelo</div>
                        <div className="text-lg font-medium text-white">{product.description.split(' ').slice(-1)[0] || 'Genérico'}</div>
                      </div>
                      <div>
                        <div className="text-xs text-gray-500 mb-1">Calidad Imagen</div>
                        <div className="text-sm text-cyan-400">{product.qualityReason || 'Pendiente de análisis'}</div>
                      </div>
                      <div>
                        <div className="text-xs text-gray-500 mb-1">Reintentos</div>
                        <div className="text-sm text-purple-400">{product.retryCount || 0}</div>
                      </div>
                    </div>
                  </div>

                  <div className="p-4 rounded-xl bg-gradient-to-r from-purple-900/10 to-transparent border border-purple-500/10">
                    <p className="text-sm text-gray-400 italic">
                      "Este producto ha sido catalogado automáticamente por el sistema ElectroBank. La imagen mostrada corresponde a la mejor coincidencia encontrada en la web."
                    </p>
                  </div>
                </div>
              </div>

              <div className="mt-8 flex gap-4">
                <button className="flex-1 py-4 bg-white text-black font-bold rounded-xl hover:bg-gray-200 transition-colors flex items-center justify-center gap-2">
                  Ver en Inventario <ChevronRight size={18} />
                </button>
                {/* Manual Action Buttons */}
                <button className="p-4 bg-white/5 border border-white/10 rounded-xl text-red-400 hover:bg-red-500/10 hover:border-red-500/30 transition-all" title="Reportar Imagen Incorrecta">
                  <Trash2 size={20} />
                </button>
              </div>
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  );
};

function App() {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('');
  const [toasts, setToasts] = useState([]);
  const [selectedProduct, setSelectedProduct] = useState(null);

  const prevProductsRef = useRef({});

  useEffect(() => {
    const fetchProducts = async () => {
      try {
        const res = await fetch('http://localhost:3001/api/products');
        const data = await res.json();

        const newToasts = [];
        const currentMap = {};

        data.forEach(p => {
          currentMap[p.sku] = p.hasImage;
          if (prevProductsRef.current[p.sku] === false && p.hasImage === true) {
            newToasts.push({
              id: Date.now() + Math.random(),
              message: `Imagen Descargada: ${p.sku}`,
              product: p
            });
          }
        });

        prevProductsRef.current = currentMap;

        if (newToasts.length > 0) {
          setToasts(prev => [...prev, ...newToasts]);
          setTimeout(() => {
            setToasts(prev => prev.slice(newToasts.length));
          }, 4000);
        }

        setProducts(data);
        setLoading(false);
      } catch (error) {
        console.error("Error fetching products:", error);
      }
    };

    fetchProducts();
    const interval = setInterval(fetchProducts, 2000);

    return () => clearInterval(interval);
  }, []);

  const removeToast = (id) => {
    setToasts(prev => prev.filter(t => t.id !== id));
  };

  const handleReject = async (e, sku) => {
    e.stopPropagation();
    if (!confirm("¿Borrar imagen y reiniciar búsqueda para este producto?")) return;
    try {
      await fetch(`http://localhost:3001/api/reject/${sku}`, { method: 'POST' });
    } catch (e) {
      console.error(e);
    }
  };

  const filteredProducts = products.filter(p =>
    p.description.toLowerCase().includes(filter.toLowerCase()) ||
    p.sku.toLowerCase().includes(filter.toLowerCase())
  );

  return (
    <div className="min-h-screen bg-[#050505] text-white font-sans overflow-x-hidden selection:bg-purple-500 selection:text-white">
      {/* Dynamic Background */}
      <div className="fixed top-0 left-0 w-full h-full overflow-hidden -z-10 pointer-events-none">
        <div className="absolute top-[-20%] left-[20%] w-[50%] h-[50%] bg-purple-600/10 rounded-full blur-[120px] animate-pulse"></div>
        <div className="absolute bottom-[-20%] right-[20%] w-[50%] h-[50%] bg-cyan-600/10 rounded-full blur-[120px] animate-pulse"></div>
        <div className="absolute top-0 left-0 w-full h-full bg-[url('https://grainy-gradients.vercel.app/noise.svg')] opacity-20 brightness-100 contrast-150 mix-blend-overlay"></div>
      </div>

      <div className="fixed bottom-5 right-5 z-50 flex flex-col items-end pointer-events-none gap-2">
        <AnimatePresence>
          {toasts.map(toast => (
            <Toast key={toast.id} message={toast.message} onClose={() => removeToast(toast.id)} />
          ))}
        </AnimatePresence>
      </div>

      <ProductModal
        product={selectedProduct}
        isOpen={!!selectedProduct}
        onClose={() => setSelectedProduct(null)}
      />

      <header className="pt-16 pb-12 text-center relative z-10 px-4">
        <motion.div
          initial={{ y: -20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          className="inline-block relative"
        >
          <h1 className="text-5xl md:text-8xl font-black text-white mb-2 tracking-tighter">
            ELECTRO<span className="text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-cyan-400">BANK</span>
          </h1>
          <div className="h-1.5 w-full bg-gradient-to-r from-purple-500 to-cyan-500 rounded-full" />
        </motion.div>

        <div className="flex flex-wrap justify-center gap-6 mt-8 text-sm font-medium tracking-wide">
          <div className="flex items-center gap-2 bg-white/5 px-4 py-2 rounded-full border border-white/5">
            <span className="w-2 h-2 rounded-full bg-white animate-pulse"></span>
            <span className="text-white">{products.length}</span> <span className="text-gray-500">Total</span>
          </div>
          <div className="flex items-center gap-2 bg-white/5 px-4 py-2 rounded-full border border-white/5">
            <span className="w-2 h-2 rounded-full bg-green-500"></span>
            <span className="text-white">{products.filter(p => p.quality === 'OK').length}</span> <span className="text-gray-500">Completos</span>
          </div>
          <div className="flex items-center gap-2 bg-white/5 px-4 py-2 rounded-full border border-white/5">
            <span className="w-2 h-2 rounded-full bg-purple-500 animate-ping"></span>
            <span className="text-white">{products.filter(p => !p.hasImage).length}</span> <span className="text-gray-500">Buscando</span>
          </div>
        </div>
      </header>

      <div className="sticky top-6 z-40 max-w-2xl mx-auto px-4 mb-12">
        <div className="relative group">
          <div className="absolute -inset-1 bg-gradient-to-r from-purple-600 to-cyan-600 rounded-2xl opacity-50 group-hover:opacity-100 transition duration-500 blur-lg"></div>
          <div className="relative flex items-center bg-[#0a0a0a] rounded-2xl border border-white/10 shadow-2xl">
            <div className="pl-6">
              <Search className="text-gray-400" size={20} />
            </div>
            <input
              type="text"
              placeholder="Buscar en el catálogo..."
              className="w-full bg-transparent text-white p-4 pl-4 rounded-2xl focus:outline-none text-lg font-medium placeholder-gray-600"
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
            />
          </div>
        </div>
      </div>

      {loading ? (
        <div className="flex flex-col justify-center items-center h-64">
          <Loader2 size={48} className="text-cyan-500 animate-spin mb-4" />
          <p className="text-cyan-400 font-mono text-sm animate-pulse">Sincronizando base de datos...</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-6 max-w-[95%] mx-auto px-4 pb-32">
          {filteredProducts.map((product) => (
            <motion.div
              layoutId={product.sku}
              key={product.sku}
              onClick={() => setSelectedProduct(product)}
              className={`group relative bg-[#0f0f11] border border-white/5 rounded-3xl overflow-hidden cursor-pointer hover:border-white/20 transition-all duration-300 flex flex-col ${!product.hasImage ? 'opacity-70 grayscale-[0.5]' : ''}`}
              whileHover={{ y: -5 }}
            >
              {/* Image Area */}
              <div className="relative h-64 p-6 flex items-center justify-center overflow-hidden bg-gradient-to-b from-[#151518] to-[#0f0f11]">
                {product.hasImage ? (
                  <>
                    <div className="absolute inset-0 bg-[radial-gradient(circle_at_center,_var(--tw-gradient-stops))] from-white/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
                    <img
                      src={product.image}
                      alt={product.description}
                      className="relative z-10 h-full w-full object-contain drop-shadow-xl transition-transform duration-500 group-hover:scale-110"
                    />

                    <div className="absolute top-3 right-3 z-20 opacity-0 group-hover:opacity-100 transition-opacity">
                      <button
                        onClick={(e) => handleReject(e, product.sku)}
                        className="p-2 bg-black/50 backdrop-blur-md rounded-full text-red-400 hover:bg-red-500 hover:text-white border border-white/10 transition-all"
                      >
                        <Trash2 size={16} />
                      </button>
                    </div>
                  </>
                ) : (
                  <div className="flex flex-col items-center justify-center text-gray-700">
                    <div className="relative p-4 rounded-full bg-white/5 border border-white/5 mb-3">
                      <Loader2 size={24} className="text-purple-500 animate-spin" />
                    </div>
                    <span className="text-xs font-mono text-gray-500 uppercase tracking-widest">Buscando...</span>
                  </div>
                )}

                <div className="absolute top-3 left-3 flex flex-col gap-2 pointer-events-none z-20">
                  {product.hasImage && (
                    <QualityBadge status={product.quality} reason={product.qualityReason} />
                  )}
                </div>
              </div>

              {/* Info Area */}
              <div className="p-5 flex-1 flex flex-col justify-between border-t border-white/5 bg-[#0f0f11] group-hover:bg-[#151518] transition-colors">
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-[10px] font-bold text-gray-500 font-mono bg-white/5 px-2 py-0.5 rounded border border-white/5">
                      SKU: {product.sku}
                    </span>
                  </div>
                  <h2 className="text-sm font-bold text-gray-200 leading-snug line-clamp-2 group-hover:text-white transition-colors">
                    {product.description}
                  </h2>
                </div>

                <div className="mt-4 flex items-center justify-between text-xs text-gray-500 font-medium">
                  <span>{product.tag || 'General'}</span>
                  <div className="flex items-center gap-1 group-hover:text-cyan-400 transition-colors">
                    Ver Detalles <ChevronRight size={14} />
                  </div>
                </div>
              </div>
            </motion.div>
          ))}
        </div>
      )}
    </div>
  );
}

export default App;
