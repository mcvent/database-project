import { useCallback, useEffect, useState } from 'react';
import { getServicesPricelist } from '../../api/dictionaries';
import { DataTable } from '../../components/ui/DataTable';
import type { TableColumn } from '../../components/ui/DataTable';
import { useToast } from '../../context/toast-context';
import type { ActualServicePrice } from '../../types/dictionary';
import { formatMoney } from '../../utils/format';

export function PricelistPanel() {
  const { showError } = useToast();
  const [items, setItems] = useState<ActualServicePrice[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  const load = useCallback(async () => {
    setIsLoading(true);
    try {
      setItems(await getServicesPricelist({ limit: 500 }));
    } catch (error) {
      showError(error);
    } finally {
      setIsLoading(false);
    }
  }, [showError]);

  useEffect(() => {
    void load();
  }, [load]);

  const columns: Array<TableColumn<ActualServicePrice>> = [
    { key: 'name', title: 'Название услуги', render: (row) => row.service_name },
    { key: 'unit', title: 'Единица измерения', render: (row) => row.unit_of_measure ?? '—' },
    { key: 'price', title: 'Актуальная цена', render: (row) => formatMoney(row.current_price) },
  ];

  return (
    <div>
      <div className="section-toolbar">
        <div>
          <h2 className="section-toolbar__title">Актуальный прейскурант услуг</h2>
          <p className="form-hint">Цены формируются представлением базы данных на текущую дату и доступны обеим ролям.</p>
        </div>
      </div>
      <DataTable columns={columns} rows={items} rowKey={(row) => row.service_name} isLoading={isLoading} />
    </div>
  );
}
