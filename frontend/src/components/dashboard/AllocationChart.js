import { motion } from 'framer-motion';
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';

const COLORS = ['#3B82F6', '#10B981', '#F59E0B', '#8B5CF6', '#EF4444'];

export default function AllocationChart({ allocations }) {
  const chartData = allocations?.map((alloc, idx) => ({
    name: alloc.asset_class,
    value: alloc.allocation_percent,
    bias: alloc.bias,
    score: alloc.total_score,
    color: COLORS[idx % COLORS.length]
  })) || [];

  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      return (
        <div className="bg-[#0A0A0A]/90 border border-[#27272A] backdrop-blur-md rounded-md shadow-xl p-2 text-xs">
          <div className="text-white font-medium">{data.name}</div>
          <div className="text-[#A1A1AA] mt-1">
            Allocation: <span className="text-white font-mono">{data.value}%</span>
          </div>
          <div className="text-[#A1A1AA]">
            Bias: <span className={`font-medium ${
              data.bias === 'Overweight' ? 'text-green-500' :
              data.bias === 'Underweight' ? 'text-red-500' : 'text-yellow-500'
            }`}>{data.bias}</span>
          </div>
        </div>
      );
    }
    return null;
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className="bg-[#0A0A0A] border border-[#27272A]/50 rounded-lg p-5 h-full"
      data-testid="allocation-chart"
    >
      <div className="text-white text-lg font-semibold mb-4">Asset Allocation</div>
      
      <div className="h-[300px]">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={chartData}
              cx="50%"
              cy="50%"
              innerRadius={60}
              outerRadius={90}
              paddingAngle={2}
              dataKey="value"
            >
              {chartData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.color} />
              ))}
            </Pie>
            <Tooltip content={<CustomTooltip />} />
          </PieChart>
        </ResponsiveContainer>
      </div>
      
      <div className="mt-4 space-y-2">
        {chartData.map((item, idx) => (
          <div key={idx} className="flex items-center justify-between text-sm">
            <div className="flex items-center gap-2">
              <div 
                className="w-3 h-3 rounded-full" 
                style={{ backgroundColor: item.color }}
              />
              <span className="text-[#A1A1AA]">{item.name}</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="font-mono text-white">{item.value}%</span>
              <span className={`text-xs px-2 py-0.5 rounded-full ${
                item.bias === 'Overweight' ? 'bg-green-500/10 text-green-500' :
                item.bias === 'Underweight' ? 'bg-red-500/10 text-red-500' :
                'bg-yellow-500/10 text-yellow-500'
              }`}>
                {item.bias}
              </span>
            </div>
          </div>
        ))}
      </div>
    </motion.div>
  );
}