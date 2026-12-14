import type { ReactNode } from 'react';
import '../../styles/tables.css';

export interface TableColumn<T> {
  key: string;
  title: string;
  render: (row: T) => ReactNode;
  className?: string;
}

interface DataTableProps<T> {
  columns: Array<TableColumn<T>>;
  rows: T[];
  rowKey: (row: T, index: number) => string | number;
  isLoading?: boolean;
  emptyText?: string;
}

export function DataTable<T>({ columns, rows, rowKey, isLoading = false, emptyText = 'Записи не найдены' }: DataTableProps<T>) {
  if (isLoading) {
    return (
      <div className="table-state" role="status">
        <div className="spinner" aria-hidden="true" />
        <span>Загрузка данных...</span>
      </div>
    );
  }

  if (rows.length === 0) {
    return <div className="table-state">{emptyText}</div>;
  }

  return (
    <div className="table-wrapper">
      <table className="data-table">
        <thead>
          <tr>
            {columns.map((column) => (
              <th key={column.key} scope="col" className={column.className}>
                {column.title}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, index) => (
            <tr key={rowKey(row, index)}>
              {columns.map((column) => (
                <td key={column.key} className={column.className}>
                  {column.render(row)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
