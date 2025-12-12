package orders

import (
	"testing"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

func TestValidateOrderQuantity(t *testing.T) {
	type args struct {
		quantity int64
		maxQty   int64
	}
	tests := []struct {
		name    string
		args    args
		wantErr bool
		errMsg  string
	}{
		{
			name:    "valid quantity within limit",
			args:    args{quantity: 100, maxQty: 1000},
			wantErr: false,
		},
		{
			name:    "valid quantity at max limit",
			args:    args{quantity: 1000, maxQty: 1000},
			wantErr: false,
		},
		{
			name:    "zero quantity should fail",
			args:    args{quantity: 0, maxQty: 1000},
			wantErr: true,
			errMsg:  "quantity must be greater than zero",
		},
		{
			name:    "negative quantity should fail",
			args:    args{quantity: -10, maxQty: 1000},
			wantErr: true,
			errMsg:  "quantity must be greater than zero",
		},
		{
			name:    "quantity exceeds max should fail",
			args:    args{quantity: 2000, maxQty: 1000},
			wantErr: true,
			errMsg:  "exceeds maximum allowed",
		},
		{
			name:    "minimum valid quantity",
			args:    args{quantity: 1, maxQty: 1000},
			wantErr: false,
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			err := ValidateOrderQuantity(tt.args.quantity, tt.args.maxQty)
			if tt.wantErr {
				require.Error(t, err)
				assert.Contains(t, err.Error(), tt.errMsg)
			} else {
				assert.NoError(t, err)
			}
		})
	}
}

func TestValidateOrderPrice(t *testing.T) {
	type args struct {
		price    float64
		minPrice float64
		maxPrice float64
	}
	tests := []struct {
		name    string
		args    args
		wantErr bool
		errMsg  string
	}{
		{
			name:    "valid price within range",
			args:    args{price: 100.50, minPrice: 1.0, maxPrice: 1000.0},
			wantErr: false,
		},
		{
			name:    "price at minimum boundary",
			args:    args{price: 1.0, minPrice: 1.0, maxPrice: 1000.0},
			wantErr: false,
		},
		{
			name:    "price at maximum boundary",
			args:    args{price: 1000.0, minPrice: 1.0, maxPrice: 1000.0},
			wantErr: false,
		},
		{
			name:    "zero price should fail",
			args:    args{price: 0, minPrice: 1.0, maxPrice: 1000.0},
			wantErr: true,
			errMsg:  "price must be greater than zero",
		},
		{
			name:    "negative price should fail",
			args:    args{price: -50.0, minPrice: 1.0, maxPrice: 1000.0},
			wantErr: true,
			errMsg:  "price must be greater than zero",
		},
		{
			name:    "price below minimum should fail",
			args:    args{price: 0.50, minPrice: 1.0, maxPrice: 1000.0},
			wantErr: true,
			errMsg:  "below minimum",
		},
		{
			name:    "price above maximum should fail",
			args:    args{price: 1500.0, minPrice: 1.0, maxPrice: 1000.0},
			wantErr: true,
			errMsg:  "exceeds maximum",
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			err := ValidateOrderPrice(tt.args.price, tt.args.minPrice, tt.args.maxPrice)
			if tt.wantErr {
				require.Error(t, err)
				assert.Contains(t, err.Error(), tt.errMsg)
			} else {
				assert.NoError(t, err)
			}
		})
	}
}

func TestValidateOrderID(t *testing.T) {
	tests := []struct {
		name    string
		id      string
		wantErr bool
		errMsg  string
	}{
		{
			name:    "valid order ID",
			id:      "ORD123456",
			wantErr: false,
		},
		{
			name:    "empty order ID should fail",
			id:      "",
			wantErr: true,
			errMsg:  "cannot be empty",
		},
		{
			name:    "order ID too long should fail",
			id:      "ORD123456789012345678901234567890123456789012345678901",
			wantErr: true,
			errMsg:  "too long",
		},
		{
			name:    "order ID at max length",
			id:      "ORD12345678901234567890123456789012345678901234567",
			wantErr: false,
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			err := ValidateOrderID(tt.id)
			if tt.wantErr {
				require.Error(t, err)
				assert.Contains(t, err.Error(), tt.errMsg)
			} else {
				assert.NoError(t, err)
			}
		})
	}
}

func TestFormatOrderID(t *testing.T) {
	tests := []struct {
		name string
		id   string
		want string
	}{
		{
			name: "lowercase to uppercase",
			id:   "ord123",
			want: "ORD123",
		},
		{
			name: "trim whitespace",
			id:   "  ORD123  ",
			want: "ORD123",
		},
		{
			name: "empty string returns empty",
			id:   "",
			want: "",
		},
		{
			name: "already uppercase unchanged",
			id:   "ORD123",
			want: "ORD123",
		},
		{
			name: "mixed case normalized",
			id:   "OrD123AbC",
			want: "ORD123ABC",
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got := FormatOrderID(tt.id)
			assert.Equal(t, tt.want, got)
		})
	}
}

